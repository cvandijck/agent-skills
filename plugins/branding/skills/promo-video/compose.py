"""Turns the recorded scenes into the video: zoom, pointer, texts, logo and music."""

import argparse
import functools
import math
import subprocess
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from look import (
    ART_DIR_PATH,
    NUM_LOGO_FRAMES,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
    draw_art,
    get_text_image_name,
)
from music import render_music
from app import BRAND
from project import WORK_DIR_PATH
from recorder import (
    FPS,
    HEIGHT,
    PIXEL_RATIO,
    WIDTH,
    CameraMove,
    Frame,
    Text,
    Timeline,
    ease,
    get_scene_dir_path,
)
from storyboard import MUSIC_PATH, SCENES

# All in frames
INTRO_LENGTH = NUM_LOGO_FRAMES + 22
OUTRO_LENGTH = NUM_LOGO_FRAMES + 112
DISSOLVE_LENGTH = 15  # That two scenes overlap
TEXT_FADE_LENGTH = 11
PRESS_LENGTH = 14  # That a ring spreads from the pointer after a press
PART_LENGTH = 150  # That one process renders at a time

TEXT_RISE_PX = 18
ACCENT_BGR = tuple(reversed(bytes.fromhex(BRAND.accent[1:])))
BACKGROUND_BGR = tuple(reversed(bytes.fromhex(BRAND.background[1:])))
# How much of the app shows behind a chapter's title.
CHAPTER_APP_SHARE = 0.2

ENCODER_OPTIONS = [
    *['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p'],
    # Without accurate rounding the grays turn slightly green
    '-vf',
    'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic',
    *['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'],
    *['-threads', '1'],
]

# Every process renders a part of its own
cv2.setNumThreads(1)


@dataclass(frozen=True)
class Camera:
    x: float
    y: float
    scale: float

    @property
    def zoom(self) -> float:
        """Video pixels per CSS pixel of the app."""
        return VIDEO_WIDTH / WIDTH * self.scale

    def project(self, point: tuple[float, float]) -> tuple[float, float]:
        return (
            (point[0] - self.x) * self.zoom + VIDEO_WIDTH / 2,
            (point[1] - self.y) * self.zoom + VIDEO_HEIGHT / 2,
        )


@dataclass(frozen=True)
class Part:
    """A scene, or the intro or outro, and where it is in the video."""

    name: str
    start: int
    length: int


# ── Images ────────────────────────────────────────────────────────────────────────────────────
@functools.lru_cache(maxsize=6)
def read_screenshot(path: Path) -> np.ndarray:
    return cv2.imread(str(path))


@functools.lru_cache(maxsize=12)
def read_art(name: str) -> tuple[np.ndarray, np.ndarray, int, int]:
    """The colors and opacity of the part of an image that is not empty, and where it lies."""
    image = cv2.imread(str(ART_DIR_PATH / name), cv2.IMREAD_UNCHANGED)
    x, y, width, height = cv2.boundingRect((image[..., 3] > 0).astype(np.uint8))
    part = image[y : y + height, x : x + width].astype(np.float32)
    return part[..., :3], part[..., 3:] / 255, x, y


def lay_art(image: np.ndarray, name: str, opacity: float = 1, dx: float = 0, dy: float = 0) -> None:
    """Draw the art over the image in place, also between two pixels, so slow moves are smooth."""
    colors, alpha, x, y = read_art(name)
    left, top = math.floor(x + dx), math.floor(y + dy)
    shift = np.array([[1, 0, x + dx - left], [0, 1, y + dy - top]], dtype=np.float32)
    height, width = alpha.shape[0] + 1, alpha.shape[1] + 1
    alpha = cv2.warpAffine(alpha, shift, (width, height))[..., None] * opacity
    colors = cv2.warpAffine(colors, shift, (width, height), borderMode=cv2.BORDER_REPLICATE)

    # Only what lies within the image
    x0, x1 = max(0, left), min(VIDEO_WIDTH, left + width)
    y0, y1 = max(0, top), min(VIDEO_HEIGHT, top + height)
    if x0 >= x1 or y0 >= y1:
        return
    part = np.s_[y0 - top : y1 - top, x0 - left : x1 - left]
    area = image[y0:y1, x0:x1]
    area[:] = (area * (1 - alpha[part]) + colors[part] * alpha[part]).astype(np.uint8)


# ── A frame of a scene ────────────────────────────────────────────────────────────────────────
def compute_camera(moves: list[CameraMove], index: int) -> Camera:
    view = np.array([moves[0].x, moves[0].y, moves[0].scale])
    for i, move in enumerate(moves[1:], start=1):
        if index < move.start:
            break
        # A next move takes over from wherever this one got to
        end = min(index, moves[i + 1].start) if i + 1 < len(moves) else index
        progress = ease(min(1, (end - move.start + 1) / max(1, move.num_frames)))
        view = view + (np.array([move.x, move.y, move.scale]) - view) * progress
    x, y, scale = view

    # Never past the edges of the window
    half_width, half_height = WIDTH / 2 / scale, HEIGHT / 2 / scale
    return Camera(
        x=min(max(x, half_width), WIDTH - half_width),
        y=min(max(y, half_height), HEIGHT - half_height),
        scale=scale,
    )


def compute_text_opacity(text: Text, index: int) -> float:
    num_shown = index - text.start + 1
    num_left = text.start + (text.num_frames or 0) - index
    return ease(max(0, min(1, num_shown / TEXT_FADE_LENGTH, num_left / TEXT_FADE_LENGTH)))


def crop_screenshot(path: Path, camera: Camera) -> np.ndarray:
    screenshot = read_screenshot(path)
    if camera.scale < 1.001:
        return cv2.resize(screenshot, (VIDEO_WIDTH, VIDEO_HEIGHT), interpolation=cv2.INTER_AREA)
    ratio = camera.zoom / PIXEL_RATIO
    if ratio < 1:
        screenshot = cv2.GaussianBlur(screenshot, (0, 0), 0.35 / ratio)
    left, top = camera.project((0, 0))
    return cv2.warpAffine(
        screenshot,
        np.array([[ratio, 0, left], [0, ratio, top]], dtype=np.float32),
        (VIDEO_WIDTH, VIDEO_HEIGHT),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def draw_pointer(image: np.ndarray, frames: list[Frame], index: int, camera: Camera) -> np.ndarray:
    pointer, is_pressed = frames[index].pointer, frames[index].is_pressed
    if pointer is None:
        return image
    x, y = camera.project(pointer)

    presses = [
        i
        for i in range(max(1, index - PRESS_LENGTH), index + 1)
        if frames[i].is_pressed and not frames[i - 1].is_pressed
    ]
    if is_pressed or presses:
        age = (index - presses[-1]) / PRESS_LENGTH if presses else 1
        with_ring = image.copy()
        # The last argument reads the coordinates in sixteenths of a pixel
        center, radius = (round(x * 16), round(y * 16)), round((14 + 22 * age) * 16)
        cv2.circle(with_ring, center, radius, ACCENT_BGR, 3, cv2.LINE_AA, 4)
        opacity = max(0.35 if is_pressed else 0, 0.9 * (1 - age))
        image = cv2.addWeighted(with_ring, opacity, image, 1 - opacity, 0)

    # The arrow's tip is at (8, 4) in its image
    lay_art(image=image, name='pointer.png', dx=x - 8, dy=y - 4)
    return image


def dim_app(image: np.ndarray, opacity: float) -> np.ndarray:
    small = cv2.resize(image, (VIDEO_WIDTH // 4, VIDEO_HEIGHT // 4), interpolation=cv2.INTER_AREA)
    dimmed = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (VIDEO_WIDTH, VIDEO_HEIGHT))
    background = np.full_like(dimmed, BACKGROUND_BGR)
    dimmed = cv2.addWeighted(dimmed, CHAPTER_APP_SHARE, background, 1 - CHAPTER_APP_SHARE, 0)
    return cv2.addWeighted(dimmed, opacity, image, 1 - opacity, 0)


def draw_scene_frame(name: str, timeline: Timeline, index: int) -> np.ndarray:
    frame = timeline.frames[index]
    dir_path = get_scene_dir_path(name)
    camera = compute_camera(moves=timeline.camera_moves, index=index)

    # The app
    image = crop_screenshot(path=dir_path / frame.image, camera=camera)
    if frame.previous_image and frame.share < 1:
        previous = crop_screenshot(path=dir_path / frame.previous_image, camera=camera)
        image = cv2.addWeighted(image, frame.share, previous, 1 - frame.share, 0)
    image = draw_pointer(image=image, frames=timeline.frames, index=index, camera=camera)

    # The texts over it
    opacities = [compute_text_opacity(text=text, index=index) for text in timeline.texts]
    for text, opacity in zip(timeline.texts, opacities, strict=True):
        if text.title and opacity > 0:
            image = dim_app(image=image, opacity=opacity)
    for i, (text, opacity) in enumerate(zip(timeline.texts, opacities, strict=True)):
        if opacity > 0:
            is_coming = index - text.start < TEXT_FADE_LENGTH
            lay_art(
                image=image,
                name=get_text_image_name(scene=name, index=i),
                opacity=opacity,
                dy=(1 - opacity) * TEXT_RISE_PX if is_coming else 0,
            )
    return image


def draw_logo_frame(index: int, is_outro: bool) -> np.ndarray:
    """The logo's animation, in from black at the start, and with the tagline out to it."""
    path = ART_DIR_PATH / f'logo-{min(index, NUM_LOGO_FRAMES - 1):03}.png'
    image = cv2.imread(str(path))
    if is_outro:
        opacity = ease(max(0, min(1, (index - NUM_LOGO_FRAMES + 1) / 20)))
        lay_art(image=image, name='tagline.png', opacity=opacity, dy=(1 - opacity) * TEXT_RISE_PX)
        brightness = ease(min(1, (OUTRO_LENGTH - 1 - index) / 24))
    else:
        brightness = min(1, (index + 1) / 10)
    return (image * brightness).astype(np.uint8)


# ── The video ─────────────────────────────────────────────────────────────────────────────────
class Film:
    def __init__(self) -> None:
        self.timelines = {
            name: Timeline.from_json((get_scene_dir_path(name) / 'timeline.json').read_text())
            for name in SCENES
        }
        lengths = {name: len(timeline.frames) for name, timeline in self.timelines.items()}
        self.parts: list[Part] = []
        start = 0
        for name, length in [('intro', INTRO_LENGTH), *lengths.items(), ('outro', OUTRO_LENGTH)]:
            self.parts.append(Part(name=name, start=start, length=length))
            start += length - DISSOLVE_LENGTH
        self.num_frames = start + DISSOLVE_LENGTH

    def draw_frame(self, index: int) -> np.ndarray:
        # Two while one part dissolves into the next
        shown = [part for part in self.parts if 0 <= index - part.start < part.length]
        images = [self._draw_part(part=part, index=index - part.start) for part in shown]
        if len(images) == 1:
            return images[0]
        share = ease((index - shown[1].start + 1) / (DISSOLVE_LENGTH + 1))
        return cv2.addWeighted(images[1], share, images[0], 1 - share, 0)

    def _draw_part(self, part: Part, index: int) -> np.ndarray:
        if part.name in self.timelines:
            return draw_scene_frame(name=part.name, timeline=self.timelines[part.name], index=index)
        return draw_logo_frame(index=index, is_outro=part.name == 'outro')


def render_frames(start: int, stop: int, path: Path) -> None:
    film = Film()
    command = [
        *['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24'],
        *['-s', f'{VIDEO_WIDTH}x{VIDEO_HEIGHT}', '-r', str(FPS), '-i', '-'],
        *ENCODER_OPTIONS,
        str(path),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for index in range(start, stop):
            encoder.stdin.write(film.draw_frame(index).tobytes())
    if encoder.returncode:
        raise subprocess.CalledProcessError(returncode=encoder.returncode, cmd=command)


def render_video(film: Film, path: Path) -> None:
    starts = range(0, film.num_frames, PART_LENGTH)
    stops = [min(start + PART_LENGTH, film.num_frames) for start in starts]
    part_paths = [WORK_DIR_PATH / f'part-{start:05}.mp4' for start in starts]
    with ProcessPoolExecutor() as pool:
        list(pool.map(render_frames, starts, stops, part_paths))
    list_path = WORK_DIR_PATH / 'parts.txt'
    list_path.write_text(''.join(f"file '{part_path}'\n" for part_path in part_paths))

    music_path = WORK_DIR_PATH / 'music.wav'
    render_music(seconds=film.num_frames / FPS, path=music_path, source_path=MUSIC_PATH)
    subprocess.run(
        [
            *['ffmpeg', '-loglevel', 'error', '-y'],
            *['-f', 'concat', '-safe', '0', '-i', str(list_path), '-i', str(music_path)],
            *['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest'],
            *['-movflags', '+faststart', str(path)],
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('path', type=Path, help='the video, or the folder of the stills')
    parser.add_argument('--stills', type=float, nargs='+', help='only draw these seconds')
    arguments = parser.parse_args()

    film = Film()
    draw_art(film.timelines)
    for part in film.parts:
        print(f'{part.start / FPS:6.1f} s  {part.name}')
    print(f'{film.num_frames / FPS:6.1f} s  end', flush=True)

    if arguments.stills is None:
        render_video(film=film, path=arguments.path)
        return
    arguments.path.mkdir(parents=True, exist_ok=True)
    for second in arguments.stills:
        image = film.draw_frame(min(film.num_frames - 1, round(second * FPS)))
        cv2.imwrite(str(arguments.path / f'{second:06.2f}.png'), image)


if __name__ == '__main__':
    main()
