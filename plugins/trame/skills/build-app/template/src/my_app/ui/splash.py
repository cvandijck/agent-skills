"""The screens around the app: while the browser connects, and once the connection closes.

They replace trame's own. The app serves the page with the splash itself. Where another web server
serves the page, as in the Docker image, write the splash into trame's built page instead:

    python -m my_app.ui.splash /app/www/index.html
"""

import html
import re
import sys
from pathlib import Path
from string import Template

from aiohttp import web
from trame_client.module import vue3
from trame_server import Server

from my_app.config import AppConfig
from my_app.ui.style import ASSETS_PATH, TITLE, read_logo_uri
from my_app.ui.themes import THEMES, ThemeColors, ThemeName

LOADING_LOGO_PATH = ASSETS_PATH / 'icons' / 'logo-loading.svg'
TRAME_PAGE_PATH = Path(vue3.www) / 'index.html'

# The app's stylesheet and theme don't exist yet, so it brings its own. `$name` is filled in.
SPLASH = Template(
    """<style>
html, body { margin: 0; background: $background; }
.splash {
    position: fixed; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px;
    color: $text; font: 20px system-ui, sans-serif;
}
.splash svg { width: 96px; height: 96px; color: $primary; }
</style>
<div class="splash" role="status" aria-label="Loading">$logo<div>$title</div></div>"""
)
# A Vue template, from which Vue drops `<style>`: the styles are inline. It can read the state.
CLOSED = Template(
    """<div role="alert" style="position: fixed; inset: 0;
 display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px;
 font: 20px system-ui, sans-serif;"
 :style="$is_dark_theme ? '$dark' : '$light'">
<img src="$logo_uri" alt="" width="96" height="96" />
<div>$title</div>
<div style="font-size: 14px;">Connection closed</div>
<a href="" style="padding: 6px 16px; border: 1px solid; border-radius: 6px;
 font-size: 14px; color: inherit; text-decoration: none;">Reload</a>
</div>"""
)


def build_page(trame_page: str, colors: ThemeColors) -> str:
    """trame's page with the app's title and icon, and the splash in place of trame's loader.

    Raises:
        ValueError: trame's page changed, and a part to replace is no longer there.
    """
    splash = SPLASH.substitute(
        background=colors.background,
        primary=colors.primary,
        text=colors.on_background,
        logo=LOADING_LOGO_PATH.read_text(encoding='utf-8'),
        title=html.escape(TITLE),
    )
    replacements = {
        r'<title>.*?</title>': f'<title>{html.escape(TITLE)}</title>',
        r'<link rel="icon"[^>]*>': f'<link rel="icon" href="{read_logo_uri()}" />',
        # The app takes the place of what is in this element
        r'<div id="app"></div>': f'<div id="app">{splash}</div>',
        # Would put trame's loader there
        r'<script>\s*fetch\("\./loading\.tpl"\).*?</script>': '',
    }
    page = trame_page
    for pattern, replacement in replacements.items():
        page, count = re.subn(pattern, lambda _, text=replacement: text, page, flags=re.DOTALL)
        if count != 1:
            raise ValueError(f'{count} matches instead of 1 in the page of trame for {pattern}')
    return page


def build_closed_template(is_dark_theme_key: str) -> str:
    """The screen for a lost connection, in the theme that the page has."""
    styles = {
        name: f'background: {colors.background}; color: {colors.on_background}'
        for name, colors in THEMES.items()
    }
    return CLOSED.substitute(
        is_dark_theme=is_dark_theme_key,
        dark=styles['dark'],
        light=styles['light'],
        logo_uri=read_logo_uri(),
        title=html.escape(TITLE),
    )


def add_splash_route(server: Server, default_theme: ThemeName) -> None:
    """Serve the page with the splash; a route added at this point goes before trame's own."""
    page = build_page(
        trame_page=TRAME_PAGE_PATH.read_text(encoding='utf-8'), colors=THEMES[default_theme]
    )

    async def get_page(_: web.Request) -> web.Response:
        # Not cached, or a browser keeps showing an older splash
        return web.Response(
            text=page, content_type='text/html', headers={'Cache-Control': 'no-store'}
        )

    def add_routes(wslink_server) -> None:
        for path in ('/', '/index.html'):
            wslink_server.app.router.add_get(path, get_page)

    server.controller.on_server_bind.add(add_routes)


if __name__ == '__main__':
    built_page_path = Path(sys.argv[1])
    built_page = build_page(
        trame_page=built_page_path.read_text(encoding='utf-8'),
        colors=THEMES[AppConfig().default_theme],
    )
    built_page_path.write_text(built_page, encoding='utf-8')
