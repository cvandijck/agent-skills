# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Shows logos side by side, on dark and light, large and at the sizes of a browser tab.

    uv run sheet.py OUT.png LOGO.svg [LOGO.svg ...] [--dark '#181818'] [--light '#f5f5f5']

The last column enlarges the pixels of the 16 px version. Add the logos that this one sits next
to, such as those of the owner's other apps, to see whether they are easy to tell apart.
"""

import argparse
import base64
import html
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROMIUM_PATH = Path('/opt/pw-browsers/chromium')  # a cloud session has a browser already
STYLE = """
body { margin: 0; }
#sheet { width: max-content; font: 15px system-ui, sans-serif; }
.row { display: flex; }
.cell { display: flex; align-items: center; gap: 22px; padding: 18px 24px; }
.name { width: 130px; overflow-wrap: anywhere; }
canvas { width: 128px; height: 128px; image-rendering: pixelated; }
"""
# At a device pixel ratio of 1 a tab's icon has 16 pixels
DRAW_PIXELS = """async () => {
    for (const canvas of document.querySelectorAll('canvas')) {
        const image = new Image(16, 16);
        image.src = canvas.dataset.src;
        await image.decode();
        canvas.getContext('2d').drawImage(image, 0, 0, 16, 16);
    }
}"""


def build_cell(path: Path, background: str, text: str) -> str:
    source = 'data:image/svg+xml;base64,' + base64.b64encode(path.read_bytes()).decode()
    images = ''.join(
        f'<img src="{source}" width="{size}" height="{size}">' for size in (128, 48, 32, 16)
    )
    return (
        f'<div class="cell" style="background: {background}; color: {text}">'
        f'<span class="name">{html.escape(path.stem)}</span>{images}'
        f'<canvas width="16" height="16" data-src="{source}"></canvas></div>'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description='Show logos side by side.')
    parser.add_argument('out', type=Path)
    parser.add_argument('logos', type=Path, nargs='+')
    parser.add_argument('--dark', default='#181818')
    parser.add_argument('--light', default='#f5f5f5')
    args = parser.parse_args()

    rows = ''.join(
        '<div class="row">'
        + build_cell(path, background=args.dark, text='#dddddd')
        + build_cell(path, background=args.light, text='#222222')
        + '</div>'
        for path in args.logos
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROMIUM_PATH if CHROMIUM_PATH.exists() else None
        )
        page = browser.new_page(device_scale_factor=2)
        page.set_content(f'<style>{STYLE}</style><div id="sheet">{rows}</div>')
        page.evaluate(DRAW_PIXELS)
        page.locator('#sheet').screenshot(path=args.out)
        browser.close()


if __name__ == '__main__':
    main()
