"""The palettes: the one place with raw colors, read by Vuetify, the CSS and the 3D view."""

THEMES = {
    'dark': {
        'dark': True,
        'colors': {
            'background': '#181818',
            'surface': '#212121',
            'primary': '#4a9eff',
            'on-background': '#dde1ed',
            'on-surface': '#dde1ed',
            'viewport': '#181818',
        },
    },
    'light': {
        'dark': False,
        'colors': {
            'background': '#f5f5f5',
            'surface': '#ffffff',
            'primary': '#1f7ae0',
            'on-background': '#1c1f28',
            'on-surface': '#1c1f28',
            'viewport': '#f5f5f5',
        },
    },
}


def get_viewport_color(is_dark_theme: bool) -> str:
    return THEMES['dark' if is_dark_theme else 'light']['colors']['viewport']


def convert_hex_to_rgb(color: str) -> tuple[float, float, float]:
    """A color such as `#ff8000` as red, green and blue from 0 to 1, as VTK takes them."""
    red, green, blue = (int(color[start : start + 2], 16) / 255 for start in (1, 3, 5))
    return red, green, blue
