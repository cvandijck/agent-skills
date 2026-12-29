"""The storyboard of a tour of the example app. Copy it and write the scenes of the script."""

from collections.abc import Callable
from pathlib import Path

from playwright.sync_api import Page
from recorder import Recorder

# An audio file at least as long as the video, or None for the piece composed in music.py.
MUSIC_PATH: Path | None = None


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
