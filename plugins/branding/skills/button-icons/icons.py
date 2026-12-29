# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Finds icons in Material Design Icons, and shows candidates the way buttons do.

    uv run icons.py search WORD [WORD ...]          names that match every word, also by alias or tag
    uv run icons.py sheet OUT.png ICON [ICON ...]   each icon on dark and light, at rest and on

An ICON is a name such as `mdi-magnify`, or an SVG file of your own. The first use downloads the
set from npm, to a cache in the home folder.
"""

import argparse
import base64
import html
import io
import json
import tarfile
import urllib.request
from functools import cache
from pathlib import Path

from playwright.sync_api import sync_playwright

MDI_VERSION = '7.4.47'
MDI_URL = f'https://registry.npmjs.org/@mdi/svg/-/svg-{MDI_VERSION}.tgz'
MDI_PATH = Path.home() / '.cache' / 'button-icons' / f'mdi-{MDI_VERSION}.tgz'
CHROMIUM_PATH = Path('/opt/pw-browsers/chromium')  # a cloud session has a browser already

THEMES = {  # background, text, muted text, accent
    'dark': ('#212121', '#dde1ed', '#8e929b', '#4a9eff'),
    'light': ('#ffffff', '#1c1f28', '#777982', '#1f7ae0'),
}
SIZES = (16, 20, 24)
STYLE = """
body { margin: 0; }
#sheet { width: max-content; font: 14px system-ui, sans-serif; }
.row { display: flex; }
.cell { display: flex; align-items: center; gap: 16px; padding: 10px 20px; }
.name { width: 190px; overflow-wrap: anywhere; }
.icon { flex: none; background: currentColor; mask: var(--icon) center / contain no-repeat; }
"""


@cache
def open_mdi() -> tarfile.TarFile:
    """The set, opened once: finding its files takes a while."""
    if not MDI_PATH.exists():
        with urllib.request.urlopen(MDI_URL, timeout=60) as response:
            content = response.read()
        MDI_PATH.parent.mkdir(parents=True, exist_ok=True)
        MDI_PATH.write_bytes(content)
    return tarfile.open(fileobj=io.BytesIO(MDI_PATH.read_bytes()))


def read_member(name: str) -> bytes:
    try:
        file = open_mdi().extractfile(f'package/{name}')
    except KeyError:
        file = None
    if file is None:
        raise SystemExit(f'error: Material Design Icons has no {name}')
    return file.read()


def search(words: list[str]) -> None:
    """Whole words first, so that `plane` is not every airplane; parts of words if there are none."""
    icons = json.loads(read_member('meta.json'))
    texts = [' '.join([icon['name'], *icon['aliases'], *icon['tags']]).lower() for icon in icons]
    words = [word.lower() for word in words]
    terms = [text.replace('-', ' ').split() for text in texts]
    for haystacks in (terms, texts):
        found = [
            icon
            for icon, haystack in zip(icons, haystacks, strict=True)
            if all(word in haystack for word in words)
        ]
        if found:
            break
    for icon in found:
        print(f'mdi-{icon["name"]}  ({", ".join(icon["aliases"])})')
    print(f'{len(found)} found')


def read_icon(icon: str) -> tuple[str, bytes]:
    """The label of an icon and its SVG."""
    if icon.startswith('mdi-'):
        return icon, read_member(f'svg/{icon.removeprefix("mdi-")}.svg')
    path = Path(icon)
    return path.stem, path.read_bytes()


def build_cell(label: str, svg: bytes, theme: str) -> str:
    background, text, muted, accent = THEMES[theme]
    uri = 'data:image/svg+xml;base64,' + base64.b64encode(svg).decode()
    # At rest in each size, on, and enlarged to judge the drawing
    looks = [(size, muted) for size in SIZES] + [(20, accent), (72, text)]
    icons = ''.join(
        f'<span class="icon" style="width: {size}px; height: {size}px; color: {color}"></span>'
        for size, color in looks
    )
    return (
        f'<div class="cell" style="background: {background}; color: {text}; '
        f"--icon: url('{uri}')\">"
        f'<span class="name">{html.escape(label)}</span>{icons}</div>'
    )


def draw_sheet(out_path: Path, icons: list[str]) -> None:
    rows = ''
    for label, svg in map(read_icon, icons):
        cells = ''.join(build_cell(label=label, svg=svg, theme=theme) for theme in THEMES)
        rows += f'<div class="row">{cells}</div>'
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROMIUM_PATH if CHROMIUM_PATH.exists() else None
        )
        page = browser.new_page(device_scale_factor=2)
        page.set_content(f'<style>{STYLE}</style><div id="sheet">{rows}</div>')
        page.locator('#sheet').screenshot(path=out_path)
        browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(description='Find and compare icons for buttons.')
    commands = parser.add_subparsers(dest='command', required=True)
    search_parser = commands.add_parser('search', help='find Material Design Icons by word')
    search_parser.add_argument('words', nargs='+')
    sheet_parser = commands.add_parser('sheet', help='show icons side by side')
    sheet_parser.add_argument('out', type=Path)
    sheet_parser.add_argument('icons', nargs='+')
    args = parser.parse_args()
    if args.command == 'search':
        search(args.words)
    else:
        draw_sheet(out_path=args.out, icons=args.icons)


if __name__ == '__main__':
    main()
