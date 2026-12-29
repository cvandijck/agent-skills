"""The stylesheet, inlined into the page so it needs no file route."""

import re
from pathlib import Path

ASSETS_PATH = Path(__file__).parent / 'assets'
CSS_PATH = ASSETS_PATH / 'css'


def read_stylesheet() -> str:
    """`app.css` with its imports, one level deep, filled in."""
    return re.sub(
        r'@import "\./([^"]+)";',
        lambda match: (CSS_PATH / match.group(1)).read_text(encoding='utf-8'),
        (CSS_PATH / 'app.css').read_text(encoding='utf-8'),
    )
