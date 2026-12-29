"""The storyboard of the example app: copy it to a project's promo folder and replace its parts."""

import sys
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Page
from project import Brand, serve
from recorder import Recorder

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
# An audio file at least as long as the video, or None for the piece composed in music.py.
MUSIC_PATH: Path | None = None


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


def record_shape(page: Page) -> Recorder:
    rec = Recorder(name='shape', page=page)
    rec.show_chapter(
        label='Shape', title='Round it off', text='Drag the slider, and the shape follows.'
    )
    rec.show_caption('From square to circle')
    slider = page.get_by_role('slider', name='Roundness').bounding_box()
    assert slider is not None
    y = slider['y'] + slider['height'] / 2
    rec.point((slider['x'] + 8, y))
    rec.drag(points=[(slider['x'] + slider['width'] - 8, y)], seconds=2)
    rec.hold(1)
    return rec


def record_color(page: Page) -> Recorder:
    rec = Recorder(name='color', page=page)
    rec.show_chapter(label='Color', title='Make it yours', text='One press gives it a new color.')
    rec.move_camera(scale=1.3, x=600, y=400)
    rec.click(page.get_by_role('button', name='Change color'), pause=1)
    return rec


# In the order they show
SCENES: dict[str, Callable[[Page], Recorder]] = {
    'shape': record_shape,
    'color': record_color,
}
