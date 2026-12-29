"""What the videos of the example app share: its look, and how to start it. Copy and adapt it."""

import sys
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Page
from project import Brand, serve

APP_DIR_PATH = Path(__file__).resolve().parent

BRAND = Brand(
    logo_html="""
        <style>
            @keyframes draw { from { stroke-dashoffset: 570 } to { stroke-dashoffset: 0 } }
            .mark { stroke-dasharray: 570; animation: draw 2s ease-in-out both }
        </style>
        <svg width="260" viewBox="0 0 200 200" fill="none" stroke="#f2a541" stroke-width="14">
            <circle class="mark" cx="100" cy="100" r="90" />
        </svg>
        <div style="font: 90px Georgia, serif; margin-top: 30px">Example</div>
    """,
    logo_build_s=2,
    tagline='Shapes, the way you want them.',
    accent='#f2a541',
    background='#14161c',
    surface='#1d2029',
    text='#e6e8ef',
    muted_text='#b4b8c6',
)


@contextmanager
def run_app(port: int) -> Generator[str]:
    """Start the app on this port and give its address."""
    url = f'http://127.0.0.1:{port}/app.html'
    command = [sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1']
    with serve(command=command, url=url, cwd=APP_DIR_PATH):
        yield url


def prepare_page(page: Page) -> None:
    """Bring a new page to where every scene starts, off camera."""
    page.get_by_role('slider', name='Roundness').wait_for()
