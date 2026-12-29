# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Shows moments of an animated SVG side by side, since a still image can't show the motion.

    uv run filmstrip.py OUT.png LOADING.svg [--frames 12] [--background '#181818']

The frames cover one loop of the longest CSS animation. The last one, outlined, is what a visitor
who asked for reduced motion sees: the whole logo, at rest.
"""

import argparse
import base64
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

CHROMIUM_PATH = Path('/opt/pw-browsers/chromium')  # a cloud session has a browser already
FRAME_SIZE = 200
NUM_COLUMNS = 6
STYLE = """
body { margin: 0; color: #4a9eff; }
#strip { display: grid; font: 13px system-ui, sans-serif; color: #888; }
#strip img { display: block; }
#strip div { text-align: center; padding-bottom: 8px; }
#strip div:last-child { outline: 2px solid #888; outline-offset: -4px; }
#logo svg { display: block; }
"""


def find_loop_ms(page: Page) -> float:
    loop_ms = page.evaluate(
        'Math.max(0, ...document.getAnimations().map(a => a.effect.getTiming().duration))'
    )
    if not loop_ms:
        raise SystemExit('error: the SVG has no CSS animation')
    return loop_ms


def main() -> None:
    parser = argparse.ArgumentParser(description='Show moments of an animated SVG.')
    parser.add_argument('out', type=Path)
    parser.add_argument('svg', type=Path)
    parser.add_argument('--frames', type=int, default=12)
    parser.add_argument('--background', default='#181818')
    args = parser.parse_args()

    size = f'width: {FRAME_SIZE}px; height: {FRAME_SIZE}px'
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROMIUM_PATH if CHROMIUM_PATH.exists() else None
        )
        page = browser.new_page(device_scale_factor=2)
        page.set_content(
            f'<style>{STYLE} body {{ background: {args.background} }}</style>'
            f'<div id="logo" style="{size}">{args.svg.read_text(encoding="utf-8")}</div>'
        )
        loop_ms = find_loop_ms(page)
        shots = []
        for index in range(args.frames):
            time_ms = loop_ms * index / args.frames
            page.evaluate(
                'ms => document.getAnimations().forEach(a => { a.pause(); a.currentTime = ms })',
                time_ms,
            )
            shots.append((f'{time_ms / 1000:.2f} s', page.locator('#logo').screenshot()))
        page.emulate_media(reduced_motion='reduce')
        if page.evaluate('document.getAnimations().length'):
            print('warning: it still moves for a visitor who asked for reduced motion')
        shots.append(('reduced motion', page.locator('#logo').screenshot()))

        page.evaluate(
            """([shots, columns, size]) => {
                const strip = document.createElement('div');
                strip.id = 'strip';
                strip.style.gridTemplateColumns = `repeat(${columns}, ${size}px)`;
                strip.style.width = `${columns * size}px`;
                for (const [label, data] of shots) {
                    const cell = document.createElement('div');
                    const image = document.createElement('img');
                    image.src = `data:image/png;base64,${data}`;
                    image.width = size;
                    cell.append(image, label);
                    strip.append(cell);
                }
                document.body.replaceChildren(strip);
            }""",
            [
                [[label, base64.b64encode(shot).decode()] for label, shot in shots],
                min(NUM_COLUMNS, len(shots)),
                FRAME_SIZE,
            ],
        )
        page.wait_for_function('[...document.images].every(image => image.complete)')
        page.locator('#strip').screenshot(path=args.out)
        browser.close()


if __name__ == '__main__':
    main()
