# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools[woff]", "resvg-py"]
# ///
"""Draws every file of the logo from one description of the mark. Copy and adapt it.

    uv run generate_logo.py OUT_DIR            write the files
    uv run generate_logo.py OUT_DIR --check    fail when a committed file differs

- `logo.svg`: the mark, also the icon of the browser tab
- `logo-loading.svg`: the mark building itself up, for the splash screen
- `logo-192.png`, `logo-512.png`: for an installed app; `logo-maskable-...png` for a system that
  crops the icon to a shape of its own
- `wordmark.svg`: the name alone, in the text color of where it is used
- `lockup-light.svg`, `lockup-dark.svg`: mark and name for a README, on a light and a dark page
"""

import argparse
import colorsys
import math
import sys
from dataclasses import dataclass
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from resvg_py import svg_to_bytes

NAME = 'Example'
ACCENT = '#f2a541'
# A font file whose license allows this use, kept next to this script with its license. Without
# one, the files with the name are left out.
FONT_PATH: Path | None = None

SIZE = 64
CENTER = SIZE / 2
MASKABLE_BACKGROUND = '#14161c'
MASKABLE_RADIUS = 0.38 * SIZE  # a system may crop to a circle with a radius of 40%
TEXT_ON_LIGHT = '#1f2328'
TEXT_ON_DARK = '#e6edf3'

# The mark: a pinwheel of six blades, lit from the top left.
NUM_BLADES = 6
RADIUS = 30
BLADE_SCALE = 0.93  # leaves a gap between neighbors
LIGHT_ANGLE = math.radians(135)

# The animation: one loop, and the shares of it at which parts start and stop appearing and at
# which the whole mark starts to fade.
LOOP_SECONDS = 4.0
REVEAL_FROM, REVEAL_UNTIL, HOLD_UNTIL = 0.03, 0.6, 0.88
GHOST_OPACITY = 0.12

Point = tuple[float, float]


@dataclass(frozen=True)
class Part:
    """A flat shape of the mark. The order of the parts is the order in which they appear."""

    points: tuple[Point, ...]
    # How the color differs from the accent: the share of the way to black (below 0) or to white
    # (above 0), and the share of the saturation that stays.
    lightness: float = 0
    saturation: float = 1

    @property
    def area(self) -> float:
        pairs = zip(self.points, self.points[1:] + self.points[:1], strict=True)
        return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in pairs)) / 2


def build_parts() -> list[Part]:
    def on_circle(angle: float, radius: float) -> Point:
        return CENTER + radius * math.cos(angle), CENTER - radius * math.sin(angle)

    parts = []
    for index in range(NUM_BLADES):
        start = math.pi / 2 - index * math.tau / NUM_BLADES  # clockwise from the top
        end = start - math.tau / NUM_BLADES
        corners = (
            on_circle(start, RADIUS),
            on_circle(end, RADIUS),
            on_circle(end, 0.3 * RADIUS),
        )
        middle = [sum(values) / 3 for values in zip(*corners, strict=True)]
        points = tuple(
            tuple(m + BLADE_SCALE * (value - m) for m, value in zip(middle, corner, strict=True))
            for corner in corners
        )
        light = math.cos((start + end) / 2 - LIGHT_ANGLE)
        parts.append(Part(points=points, lightness=0.4 * light, saturation=1 - 0.25 * abs(light)))
    return parts


def compute_shade(accent: str, part: Part) -> str:
    channels = (int(accent[start : start + 2], 16) / 255 for start in (1, 3, 5))
    hue, lightness, saturation = colorsys.rgb_to_hls(*channels)
    room = 1 - lightness if part.lightness > 0 else lightness
    shade = colorsys.hls_to_rgb(
        hue, lightness + part.lightness * room, saturation * part.saturation
    )
    return '#' + ''.join(f'{round(255 * channel):02x}' for channel in shade)


def build_polygon(part: Part, accent: str, attributes: str = '') -> str:
    points = ' '.join(f'{x:.2f},{y:.2f}' for x, y in part.points)
    return f'<polygon{attributes} points="{points}" fill="{compute_shade(accent, part)}"/>'


def build_mark(accent: str = ACCENT) -> str:
    return ''.join(build_polygon(part, accent) for part in build_parts())


def build_svg(body: str, width: float = SIZE, height: float = SIZE) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}">{body}</svg>\n'
    )


def build_loading_mark(accent: str = ACCENT) -> str:
    """The parts appear one by one over a faint copy, hold, and fade.

    A part gets time in proportion to its area, so small ones don't flash by. Without animation
    the whole mark shows. The class names are prefixed, as the splash puts this SVG in its page.
    """
    parts = build_parts()
    total_area = sum(part.area for part in parts)
    loop = f'{LOOP_SECONDS:g}s'
    styles = [
        (
            f'.logo-loading{{animation:logo-loading {loop} linear infinite}}'
            f'@keyframes logo-loading{{0%,{100 * HOLD_UNTIL:g}%{{opacity:1}}100%{{opacity:0}}}}'
        )
    ]
    polygons, shown_area = [], 0.0
    for index, part in enumerate(parts):
        shown_from = REVEAL_FROM + (REVEAL_UNTIL - REVEAL_FROM) * shown_area / total_area
        shown_area += part.area
        name = f'logo-loading-{index}'
        styles.append(
            f'.{name}{{animation:{name} {loop} step-end infinite}}'
            f'@keyframes {name}{{0%{{opacity:0}}{100 * shown_from:.2f}%,100%{{opacity:1}}}}'
        )
        polygons.append(build_polygon(part, accent, f' class="{name}"'))
    styles.append(
        '@media (prefers-reduced-motion:reduce){.logo-loading,.logo-loading *{animation:none}}'
    )
    return build_svg(
        f'<style>{"".join(styles)}</style>'
        f'<g opacity="{GHOST_OPACITY}">{build_mark(accent)}</g>'
        f'<g class="logo-loading">{"".join(polygons)}</g>'
    )


def build_maskable_mark() -> str:
    """The mark on a filled square, small enough to survive a crop to a circle."""
    reach = max(
        math.hypot(x - CENTER, y - CENTER) for part in build_parts() for x, y in part.points
    )
    scale = MASKABLE_RADIUS / reach
    offset = CENTER * (1 - scale)
    return build_svg(
        f'<rect width="{SIZE}" height="{SIZE}" fill="{MASKABLE_BACKGROUND}"/>'
        f'<g transform="translate({offset:.2f} {offset:.2f}) scale({scale:.3f})">{build_mark()}</g>'
    )


def build_name_path(font_path: Path, size: float) -> tuple[str, tuple[float, ...]]:
    """The name as outlines, so that it needs no font, and its bounds; the baseline is at 0."""
    font = TTFont(font_path)
    glyphs, names = font.getGlyphSet(), font.getBestCmap()
    scale = size / font['head'].unitsPerEm
    path_pen = SVGPathPen(glyphs, ntos=lambda value: f'{value:.2f}'.rstrip('0').rstrip('.'))
    bounds_pen = BoundsPen(glyphs)
    x = 0.0
    for character in NAME:
        glyph = glyphs[names[ord(character)]]
        for pen in (path_pen, bounds_pen):
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, 0)))  # a font's y points up
        x += glyph.width * scale
    return path_pen.getCommands(), bounds_pen.bounds


def build_wordmark(font_path: Path) -> str:
    path, (x0, y0, x1, y1) = build_name_path(font_path, size=48)
    return build_svg(
        f'<path transform="translate({-x0:.2f} {-y0:.2f})" d="{path}" fill="currentColor"/>',
        width=round(x1 - x0, 2),
        height=round(y1 - y0, 2),
    )


def build_lockup(font_path: Path, text_color: str) -> str:
    """The mark above the name."""
    path, (x0, y0, x1, y1) = build_name_path(font_path, size=36)
    width, gap = max(SIZE, x1 - x0) + 4, 10
    return build_svg(
        f'<g transform="translate({(width - SIZE) / 2:.2f} 0)">{build_mark()}</g>'
        f'<path transform="translate({(width - x1 - x0) / 2:.2f} {SIZE + gap - y0:.2f})" '
        f'd="{path}" fill="{text_color}"/>',
        width=round(width, 2),
        height=round(SIZE + gap + y1 - y0 + 2, 2),
    )


def build_files() -> dict[str, bytes]:
    mark = build_svg(build_mark())
    texts = {'logo.svg': mark, 'logo-loading.svg': build_loading_mark()}
    if FONT_PATH is not None:
        texts['wordmark.svg'] = build_wordmark(FONT_PATH)
        texts['lockup-light.svg'] = build_lockup(FONT_PATH, TEXT_ON_LIGHT)
        texts['lockup-dark.svg'] = build_lockup(FONT_PATH, TEXT_ON_DARK)
    files = {name: text.encode() for name, text in texts.items()}
    for size in (192, 512):
        files[f'logo-{size}.png'] = svg_to_bytes(svg_string=mark, width=size, height=size)
        files[f'logo-maskable-{size}.png'] = svg_to_bytes(
            svg_string=build_maskable_mark(), width=size, height=size
        )
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description='Draw the files of the logo.')
    parser.add_argument('out_dir', type=Path)
    parser.add_argument('--check', action='store_true', help='compare instead of write')
    args = parser.parse_args()

    files = build_files()
    if args.check:
        # Only the SVGs: another version of the renderer may compress the same PNG differently
        stale = [
            name
            for name, content in files.items()
            if name.endswith('.svg')
            and not ((path := args.out_dir / name).is_file() and path.read_bytes() == content)
        ]
        print('\n'.join(f'{name} differs from what the script draws' for name in stale) or 'ok')
        return 1 if stale else 0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (args.out_dir / name).write_bytes(content)
        print(args.out_dir / name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
