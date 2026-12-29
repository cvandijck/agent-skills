"""The browser owns the theme: it keeps the choice, and mirrors it into state for the server."""

from trame.widgets import client

from my_app.ui.style import ASSETS_PATH

_ACTIVE_THEME = '$vuetify.theme.global.name'


def build_theme_script() -> client.Script:
    """Gives expressions `utils.themeStorage`; add it before `apply_stored_theme`."""
    script = (ASSETS_PATH / 'js' / 'theme.js').read_text(encoding='utf-8')
    return client.Script(f"{script}\nsetupThemeStorage('my-app.theme');")


def apply_stored_theme(is_dark_theme_key: str) -> str:
    """Client expression, for when the page opens."""
    return (
        f'$vuetify.theme.change(utils.themeStorage.read({_ACTIVE_THEME})); '
        f"{is_dark_theme_key} = {_ACTIVE_THEME} === 'dark'"
    )


def toggle_theme(is_dark_theme_key: str) -> str:
    """Client expression, for the theme button."""
    return (
        f'$vuetify.theme.toggle(); utils.themeStorage.write({_ACTIVE_THEME}); '
        f"{is_dark_theme_key} = {_ACTIVE_THEME} === 'dark'"
    )
