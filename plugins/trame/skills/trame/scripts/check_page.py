"""Open a running trame app in Chromium, print the page's errors and take a screenshot.

Needs Playwright: `pip install playwright` and `playwright install chromium`.
"""

import argparse
import sys

from playwright.sync_api import sync_playwright


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('screenshot', help='PNG file to write')
    parser.add_argument('--size', default='1440x810', help='such as 390x844 for a phone')
    parser.add_argument('--wait', type=float, default=6, help='seconds before the screenshot')
    parser.add_argument('--chromium', help='path of a Chromium other than Playwright its own')
    args = parser.parse_args()
    width, height = (int(length) for length in args.size.split('x'))

    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=args.chromium,
            args=['--enable-unsafe-swiftshader'],  # WebGL without a GPU
        )
        page = browser.new_page(viewport={'width': width, 'height': height})
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on(
            'console',
            lambda message: errors.append(message.text) if message.type == 'error' else None,
        )
        page.goto(args.url)
        page.wait_for_timeout(args.wait * 1000)
        page.screenshot(path=args.screenshot)
        browser.close()

    # Without a launcher the page's first request fails, which is normal.
    errors = [error for error in errors if '405 (Method Not Allowed)' not in error]
    print('\n'.join(errors) or 'No errors in the page')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
