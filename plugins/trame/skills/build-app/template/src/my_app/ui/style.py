"""What the page and the splash share, and the stylesheet, inlined so it needs no file route."""

import base64
import re
from pathlib import Path

ASSETS_PATH = Path(__file__).parent / 'assets'
CSS_PATH = ASSETS_PATH / 'css'
LOGO_PATH = ASSETS_PATH / 'icons' / 'logo.svg'
TITLE = 'My App'


def read_stylesheet() -> str:
    """`app.css` with its imports, one level deep, filled in."""
    return re.sub(
        r'@import "\./([^"]+)";',
        lambda match: (CSS_PATH / match.group(1)).read_text(encoding='utf-8'),
        (CSS_PATH / 'app.css').read_text(encoding='utf-8'),
    )


def read_logo_uri() -> str:
    """The logo as a data URI, for an image or the icon of the browser tab."""
    return 'data:image/svg+xml;base64,' + base64.b64encode(LOGO_PATH.read_bytes()).decode()
