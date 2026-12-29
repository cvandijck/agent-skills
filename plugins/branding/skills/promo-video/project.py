"""What a project supplies for its video, and where that is found."""

import base64
import os
import subprocess
import time
import urllib.request
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

# The project's promo folder, which holds storyboard.py; make.sh sets it.
PROMO_DIR_PATH = Path(os.environ['PROMO_DIR'])
# Recordings and images; make.sh keeps the folder out of Git.
WORK_DIR_PATH = PROMO_DIR_PATH / '.work'


@dataclass(frozen=True)
class Brand:
    """The look of the texts and of the opening and closing logo, taken from the app itself."""

    # HTML of the logo, in the middle of the video. Its CSS or SVG animations play at the start
    # and the end; `logo_build_s` is when they have drawn the whole logo.
    logo_html: str
    logo_build_s: float
    tagline: str
    # Colors as #rrggbb.
    accent: str
    background: str
    surface: str
    text: str
    muted_text: str
    title_font: str = 'Georgia, serif'
    text_font: str = 'system-ui, sans-serif'
    # The @font-face rules of those fonts, with the files inside: see `encode_file`.
    font_css: str = ''


def encode_file(path: Path, content_type: str) -> str:
    """A file as a data URI, for a font or an image inside CSS or HTML."""
    return f'data:{content_type};base64,{base64.b64encode(path.read_bytes()).decode()}'


@contextmanager
def serve(
    command: list[str],
    url: str,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    timeout_s: float = 90,
) -> Generator[None]:
    """Run a server while the block runs, from the moment its address answers."""
    WORK_DIR_PATH.mkdir(parents=True, exist_ok=True)
    log_path = WORK_DIR_PATH / f'app-{url.split(":")[-1].split("/")[0]}.log'
    with log_path.open('w') as log_file:
        server = subprocess.Popen(
            command, cwd=cwd, env=os.environ | (env or {}), stdout=log_file, stderr=log_file
        )
    try:
        deadline = time.monotonic() + timeout_s
        while not _is_served(url):
            if server.poll() is not None or time.monotonic() > deadline:
                raise RuntimeError(f'The app did not start, see {log_path}')
            time.sleep(0.1)
        yield
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


def _is_served(url: str) -> bool:
    try:
        urllib.request.urlopen(url, timeout=5).close()
    except OSError:
        return False
    return True
