"""How the texts, the pointer and the logo look, drawn by the browser as transparent images."""

import html

from playwright.sync_api import Page, sync_playwright
from project import WORK_DIR_PATH
from recorder import (
    CLOUD_CHROMIUM_PATH,
    FPS,
    WIDTH,
    Text,
    Timeline,
)
from storyboard import BRAND

VIDEO_WIDTH, VIDEO_HEIGHT = 1920, 1080
ART_DIR_PATH = WORK_DIR_PATH / 'art'

NUM_LOGO_FRAMES = round(BRAND.logo_build_s * FPS) + 1

STYLE = f"""
{BRAND.font_css}
* {{ margin: 0; box-sizing: border-box }}
body {{
    width: {VIDEO_WIDTH}px; height: {VIDEO_HEIGHT}px;
    font-family: {BRAND.text_font}; color: {BRAND.text};
    display: flex; flex-direction: column; align-items: center; justify-content: center;
}}
.label {{
    font-size: 22px; letter-spacing: .16em; text-transform: uppercase; color: {BRAND.accent};
}}
.title {{ font: 400 104px/1.1 {BRAND.title_font}; margin: 20px 0 26px; text-align: center }}
.text {{
    font-size: 34px; line-height: 1.5; text-wrap: balance; max-width: 1080px;
    text-align: center; color: {BRAND.muted_text};
}}
.tagline {{ position: absolute; top: 800px }}
.caption {{
    position: absolute; bottom: 74px; transform: translateX(-50%); white-space: nowrap;
    background: {BRAND.surface}; border: 1px solid {BRAND.text}26;
    border-left: 3px solid {BRAND.accent}; border-radius: 8px; padding: 17px 28px;
    font-size: 28px; box-shadow: 0 8px 28px #0008;
}}
.logo {{
    background: {BRAND.background}; position: fixed; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
}}
"""
POINTER_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 32 32">
<path d="M4 2 L4 22 L9.2 17.4 L12.6 25 L16 23.5 L12.7 16.1 L19.6 15.6 Z" fill="#fff"
 stroke="#181818" stroke-width="1.6" stroke-linejoin="round"/></svg>
"""


def get_text_image_name(scene: str, index: int) -> str:
    return f'{scene}-{index}.png'


def draw_art(timelines: dict[str, Timeline]) -> None:
    ART_DIR_PATH.mkdir(parents=True, exist_ok=True)
    head = f'<style>{STYLE}</style>'
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CLOUD_CHROMIUM_PATH if CLOUD_CHROMIUM_PATH.exists() else None
        )
        page = browser.new_page(viewport={'width': VIDEO_WIDTH, 'height': VIDEO_HEIGHT})

        bodies = {
            get_text_image_name(scene=scene, index=i): _build_text_html(text)
            for scene, timeline in timelines.items()
            for i, text in enumerate(timeline.texts)
        }
        bodies['tagline.png'] = f'<div class="text tagline">{html.escape(BRAND.tagline)}</div>'
        for name, body in bodies.items():
            page.set_content(head + body)
            page.evaluate('document.fonts.ready')
            page.screenshot(path=ART_DIR_PATH / name, omit_background=True)

        page.set_content(POINTER_SVG)
        page.locator('svg').screenshot(path=ART_DIR_PATH / 'pointer.png', omit_background=True)
        _draw_logo_frames(page=page, head=head)
        browser.close()


def _build_text_html(text: Text) -> str:
    content = html.escape(text.text)
    if not text.title:
        left = text.x * VIDEO_WIDTH / WIDTH
        return f'<div class="caption" style="left: {left}px">{content}</div>'
    return (
        f'<div class="label">{html.escape(text.label)}</div>'
        f'<div class="title">{html.escape(text.title)}</div>'
        f'<div class="text">{content}</div>'
    )


def _draw_logo_frames(page: Page, head: str) -> None:
    """The logo's animation, stopped at the time of each frame."""
    page.set_content(f'{head}<div class="logo">{BRAND.logo_html}</div>')
    page.evaluate('document.fonts.ready')
    page.evaluate('document.getAnimations().forEach((animation) => animation.pause())')
    for i in range(NUM_LOGO_FRAMES):
        page.evaluate(
            """(time) => document.getAnimations().forEach((animation) => {
                animation.currentTime = time;
            })""",
            i / FPS * 1000,
        )
        page.screenshot(path=ART_DIR_PATH / f'logo-{i:03}.png')
