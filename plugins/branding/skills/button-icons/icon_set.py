# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""The icon set for technical and 3D apps, in an outline and a solid style.

    uv run icon_set.py list                          the meaning of each icon, and its names
    uv run icon_set.py copy STYLE FOLDER             the set's own drawings, as SVG files
    uv run icon_set.py copy STYLE FOLDER --with-mdi  the Material Design Icons too
    uv run icon_set.py sheets                        draw the two sheets again, after a change

STYLE is `outline` or `solid`. A drawing keeps its file name in both, such as `edges.svg`, so an app
changes style without changing its code. The set is `icon-set/icons.json`.
"""

import argparse
import base64
import html
import json
from pathlib import Path

from icons import CHROMIUM_PATH, THEMES, read_icon
from playwright.sync_api import sync_playwright

SET_PATH = Path(__file__).parent / 'icon-set'
STYLES = ('outline', 'solid')
SOLID_SUFFIX = '-solid'

# Rows of controls to judge the styles in. `*` marks one that is on, `|` a divider.
ROWS = {
    '3D view': 'Fit view | Isometric view, View from X, View from Y, View from Z | '
    'Orientation axes*, Projection\\, perspective now, Edges of a mesh* | Save a screenshot',
    'Title bar': 'Menu\\, show the panels | Undo, Redo, Files, Node graph*, '
    'Appearance\\, accent color, Light or dark theme',
    'Row of a part': 'Mesh\\, object | Shown*, Edges of a mesh, Show names, Opacity, '
    'Representation, Shading\\, smooth now, Color of a part',
    'Row of a landmark': 'Landmark | Mark a region, Rename, Remove',
}
STYLE = """
body { margin: 0; }
#sheet { width: max-content; font: 15px system-ui, sans-serif; }
.theme { min-width: 640px; padding: 12px 26px 26px; }
.table { columns: 3 380px; column-gap: 40px; width: 1220px; }
.group { break-inside: avoid; }
.row { display: grid; grid-template-columns: 240px 80px 60px; align-items: center;
  min-height: 38px; border-bottom: 1px solid #8883; }
.head { padding-top: 14px; font-weight: 600; }
.controls { display: flex; align-items: center; gap: 16px; min-height: 36px; }
.label { width: 210px; opacity: 0.65; }
.divider { width: 1px; height: 20px; background: #8886; }
.icon { display: block; background: currentColor; mask: var(--icon) center / contain no-repeat; }
"""


def read_set() -> dict[str, list[dict[str, str]]]:
    return json.loads((SET_PATH / 'icons.json').read_text(encoding='utf-8'))


def read_svg(name: str) -> bytes:
    """The SVG of a Material Design icon, or of one of the set's own drawings."""
    return read_icon(name if name.startswith('mdi-') else str(SET_PATH / 'svg' / f'{name}.svg'))[1]


def print_set() -> None:
    for group, icons in read_set().items():
        print(f'\n{group}')
        for icon in icons:
            names = [icon['outline']] if icon['outline'] == icon['solid'] else map(icon.get, STYLES)
            print(f'  {icon["meaning"]:30} {"  /  ".join(names)}')


def copy_set(style: str, folder: Path, with_mdi: bool) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    names = {icon[style] for icons in read_set().values() for icon in icons}
    for name in sorted(names):
        if name.startswith('mdi-') and not with_mdi:
            continue
        path = folder / f'{name.removesuffix(SOLID_SUFFIX)}.svg'
        path.write_bytes(read_svg(name))
        print(path)


def build_icon(name: str, size: int, color: str) -> str:
    uri = 'data:image/svg+xml;base64,' + base64.b64encode(read_svg(name)).decode()
    return (
        f'<span class="icon" style="width: {size}px; height: {size}px; color: {color}; '
        f"--icon: url('{uri}')\"></span>"
    )


def build_theme(theme: str, content: str) -> str:
    background, text, _, _ = THEMES[theme]
    return f'<div class="theme" style="background: {background}; color: {text}">{content}</div>'


def build_table() -> str:
    muted = THEMES['dark'][2]
    rows = ''
    for group, icons in read_set().items():
        rows += f'<div class="group"><div class="row head"><span>{group}</span>'
        rows += '<span>Outline</span><span>Solid</span></div>'
        for icon in icons:
            cells = ''.join(build_icon(icon[style], size=22, color=muted) for style in STYLES)
            rows += f'<div class="row"><span>{html.escape(icon["meaning"])}</span>{cells}</div>'
        rows += '</div>'
    return build_theme(theme='dark', content=f'<div class="table">{rows}</div>')


def build_controls(theme: str) -> str:
    _, _, muted, accent = THEMES[theme]
    icons = {icon['meaning']: icon for icons in read_set().values() for icon in icons}
    rows = ''
    for label, controls in ROWS.items():
        for style in STYLES:
            groups = []
            for group in controls.replace('\\,', '\0').split(' | '):
                drawn = ''
                for control in group.split(', '):
                    meaning = control.replace('\0', ',').removesuffix('*')
                    color = accent if control.endswith('*') else muted
                    drawn += build_icon(icons[meaning][style], size=20, color=color)
                groups.append(drawn)
            divider = '<span class="divider"></span>'
            rows += (
                f'<div class="controls"><span class="label">{label}, {style}</span>'
                f'{divider.join(groups)}</div>'
            )
    return build_theme(theme=theme, content=rows)


def draw_sheets() -> None:
    sheets = {
        'sheet.png': build_table(),
        'sheet-in-place.png': ''.join(build_controls(theme) for theme in THEMES),
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROMIUM_PATH if CHROMIUM_PATH.exists() else None
        )
        page = browser.new_page(device_scale_factor=2)
        for name, content in sheets.items():
            page.set_content(f'<style>{STYLE}</style><div id="sheet">{content}</div>')
            page.locator('#sheet').screenshot(path=SET_PATH / name)
        browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(description='Use the icon set for technical and 3D apps.')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('list', help='show the meaning and names of each icon')
    copy_parser = commands.add_parser('copy', help='copy the SVG files into an app')
    copy_parser.add_argument('style', choices=STYLES)
    copy_parser.add_argument('folder', type=Path)
    copy_parser.add_argument('--with-mdi', action='store_true')
    commands.add_parser('sheets', help='draw the sheets again')
    args = parser.parse_args()
    if args.command == 'list':
        print_set()
    elif args.command == 'copy':
        copy_set(style=args.style, folder=args.folder, with_mdi=args.with_mdi)
    else:
        draw_sheets()


if __name__ == '__main__':
    main()
