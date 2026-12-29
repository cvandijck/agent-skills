"""Records a web app frame by frame, so the video is smooth however slowly the machine draws."""

import json
import math
import shutil
import time
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path

from playwright.sync_api import Locator, Page, sync_playwright
from project import WORK_DIR_PATH

CLOUD_CHROMIUM_PATH = Path('/opt/pw-browsers/chromium')

FPS = 30
# The app's window in CSS pixels. Twice as many real pixels keep a zoom sharp.
WIDTH, HEIGHT, PIXEL_RATIO = 1440, 810, 2


# ── The timeline of a scene, which compose.py turns into video ────────────────────────────────
@dataclass
class Frame:
    image: str
    pointer: tuple[float, float] | None
    is_pressed: bool
    # The image it fades from, and how far that is.
    previous_image: str | None = None
    share: float = 1.0


@dataclass
class CameraMove:
    start: int
    num_frames: int
    x: float
    y: float
    scale: float


@dataclass
class Text:
    start: int
    # None while it still shows.
    num_frames: int | None
    text: str
    # A chapter has a title and pauses the app; a caption has none and shows while the app moves.
    title: str = ''
    label: str = ''
    x: float = WIDTH / 2


@dataclass
class Timeline:
    frames: list[Frame]
    camera_moves: list[CameraMove]
    texts: list[Text]

    @classmethod
    def from_json(cls, content: str) -> 'Timeline':
        fields = json.loads(content)
        return cls(
            frames=[Frame(**frame) for frame in fields['frames']],
            camera_moves=[CameraMove(**move) for move in fields['camera_moves']],
            texts=[Text(**text) for text in fields['texts']],
        )

    def to_json(self) -> str:
        return json.dumps(asdict(self))


def ease(progress: float) -> float:
    """Start and stop gently, for a progress from 0 to 1."""
    return progress * progress * (3 - 2 * progress)


def get_scene_dir_path(name: str) -> Path:
    return WORK_DIR_PATH / 'scenes' / name


@contextmanager
def open_page(url: str) -> Generator[Page]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CLOUD_CHROMIUM_PATH if CLOUD_CHROMIUM_PATH.exists() else None,
            args=['--enable-unsafe-swiftshader'],  # WebGL without a GPU
        )
        context = browser.new_context(
            viewport={'width': WIDTH, 'height': HEIGHT}, device_scale_factor=PIXEL_RATIO
        )
        context.set_default_timeout(12_000)
        page = context.new_page()
        page.goto(url)
        yield page
        browser.close()


def get_center(locator: Locator) -> tuple[float, float]:
    locator.scroll_into_view_if_needed()
    box = locator.bounding_box()
    if box is None:
        raise RuntimeError(f'Not on the page: {locator}')
    return box['x'] + box['width'] / 2, box['y'] + box['height'] / 2


class Recorder:
    """Drives the app's real controls and notes each frame of the video.

    A frame that shows the app as it was reuses the last screenshot, so holding and moving the
    pointer cost nothing. The pointer, the zoom and the texts are drawn later, by compose.py.
    """

    def __init__(self, name: str, page: Page, caption_x: float = WIDTH / 2) -> None:
        """Start a scene; its captions show around ``caption_x`` unless one says otherwise."""
        self._name = name
        self._page = page
        self._caption_x = caption_x
        self._dir_path = get_scene_dir_path(name)
        shutil.rmtree(self._dir_path, ignore_errors=True)
        self._dir_path.mkdir(parents=True)

        whole = CameraMove(start=0, num_frames=0, x=WIDTH / 2, y=HEIGHT / 2, scale=1)
        self._timeline = Timeline(frames=[], camera_moves=[whole], texts=[])
        self._pointer = (WIDTH * 0.62, HEIGHT * 0.6)
        self._is_pointer_visible = True
        self._is_pressed = False
        self._num_images = 0
        self._image = self._take_screenshot()

    # ── Frames ────────────────────────────────────────────────────────────────────────────────
    def hold(self, seconds: float) -> None:
        for _ in range(round(seconds * FPS)):
            self._add_frame()

    def refresh(self, seconds: float = 0.27) -> None:
        """Take the page as it is now, and fade to it."""
        previous_image, self._image = self._image, self._take_screenshot()
        num_frames = max(1, round(seconds * FPS))
        for i in range(1, num_frames + 1):
            self._add_frame(previous_image=previous_image, share=ease(i / num_frames))

    def move_camera(
        self,
        scale: float = 1,
        x: float = WIDTH / 2,
        y: float = HEIGHT / 2,
        seconds: float = 1,
    ) -> None:
        """Start zooming to this point; the frames that follow show it."""
        self._timeline.camera_moves.append(
            CameraMove(
                start=len(self._timeline.frames),
                num_frames=round(seconds * FPS),
                x=x,
                y=y,
                scale=scale,
            )
        )

    def _add_frame(self, previous_image: str | None = None, share: float = 1) -> None:
        self._timeline.frames.append(
            Frame(
                image=self._image,
                pointer=self._pointer if self._is_pointer_visible else None,
                is_pressed=self._is_pressed,
                previous_image=previous_image,
                share=share,
            )
        )

    # ── Texts ─────────────────────────────────────────────────────────────────────────────────
    def show_chapter(self, label: str, title: str, text: str, seconds: float = 4) -> None:
        """Pause the app, dimmed, under a title and its explanation."""
        self._timeline.texts.append(
            Text(
                start=len(self._timeline.frames),
                num_frames=round(seconds * FPS),
                text=text,
                title=title,
                label=label,
            )
        )
        self._is_pointer_visible = False
        self.hold(seconds)
        self._is_pointer_visible = True

    def show_caption(self, text: str, x: float | None = None) -> None:
        """Show a line low in the window, around ``x``, in place of the one before."""
        self.hide_caption()
        self._timeline.texts.append(
            Text(
                start=len(self._timeline.frames),
                num_frames=None,
                text=text,
                x=self._caption_x if x is None else x,
            )
        )

    def hide_caption(self) -> None:
        for text in self._timeline.texts:
            if text.num_frames is None:
                text.num_frames = len(self._timeline.frames) - text.start

    # ── Pointer ───────────────────────────────────────────────────────────────────────────────
    def point(self, target: Locator | tuple[float, float], seconds: float | None = None) -> None:
        x, y = target if isinstance(target, tuple) else get_center(target)
        start_x, start_y = self._pointer
        if seconds is None:
            seconds = min(1.0, 0.35 + math.hypot(x - start_x, y - start_y) / 1500)
        num_frames = max(1, round(seconds * FPS))
        for i in range(1, num_frames + 1):
            progress = ease(i / num_frames)
            self._pointer = (start_x + (x - start_x) * progress, start_y + (y - start_y) * progress)
            self._add_frame()
        self._page.mouse.move(x, y)

    def click(
        self, target: Locator | tuple[float, float], pause: float = 0, fade: float = 0.27
    ) -> None:
        """Click, wait until the app has answered, fade to that and hold it for ``pause``."""
        self.point(target)
        self.hold(0.1)
        before = self._peek()
        self._is_pressed = True
        self._page.mouse.down()
        self.hold(0.1)
        self._page.mouse.up()
        self._is_pressed = False
        self.settle(before=before)
        self._page.wait_for_timeout(350)
        self.settle()
        self.refresh(fade)
        self.hold(pause)

    def drag(self, points: list[tuple[float, float]], seconds: float) -> None:
        """Press at the pointer and move through the points, with a screenshot per frame."""
        self._is_pressed = True
        self._page.mouse.down()
        for x, y in points:
            start_x, start_y = self._pointer
            num_frames = max(1, round(seconds / len(points) * FPS))
            for i in range(1, num_frames + 1):
                progress = ease(i / num_frames)
                before = self._peek()
                self._pointer = (
                    start_x + (x - start_x) * progress,
                    start_y + (y - start_y) * progress,
                )
                self._page.mouse.move(*self._pointer)
                self.settle(before=before, timeout_s=0.7, num_still=1)
                self._image = self._take_screenshot()
                self._add_frame()
        self._page.mouse.up()
        self._is_pressed = False
        self._page.wait_for_timeout(400)
        self.settle()
        self.refresh(0.13)

    # ── Page ──────────────────────────────────────────────────────────────────────────────────
    def settle(
        self, before: bytes | None = None, timeout_s: float = 1.6, num_still: int = 2
    ) -> None:
        """Wait until the page has changed from ``before``, if given, and then stopped changing."""
        deadline = time.monotonic() + timeout_s
        latest = self._peek()
        while before is not None and latest == before and time.monotonic() < deadline:
            time.sleep(0.03)
            latest = self._peek()

        deadline = time.monotonic() + 5
        num_same = 0
        while num_same < num_still and time.monotonic() < deadline:
            time.sleep(0.06)
            previous, latest = latest, self._peek()
            num_same = num_same + 1 if latest == previous else 0

    def save(self) -> None:
        self.hide_caption()
        (self._dir_path / 'timeline.json').write_text(self._timeline.to_json())
        seconds = len(self._timeline.frames) / FPS
        print(f'{self._name}: {seconds:.1f} s, {self._num_images} images', flush=True)

    def _take_screenshot(self) -> str:
        name = f'{self._num_images:05}.jpg'
        self._num_images += 1
        self._page.screenshot(path=self._dir_path / name, type='jpeg', quality=95)
        return name

    def _peek(self) -> bytes:
        """A small, quick screenshot, to see whether the page changes."""
        return self._page.screenshot(type='jpeg', quality=60, scale='css')
