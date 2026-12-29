"""The palettes: the one place with raw colors, read by Vuetify, the CSS and the 3D view."""

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

ThemeName = Literal['dark', 'light']
HexColor = Annotated[str, Field(pattern=r'^#[0-9a-fA-F]{6}$')]


class ThemeColors(BaseModel):
    """The aliases are Vuetify's names for the colors."""

    model_config = ConfigDict(extra='forbid', frozen=True, validate_by_name=True)

    background: HexColor
    surface: HexColor
    primary: HexColor
    on_background: HexColor = Field(alias='on-background')
    on_surface: HexColor = Field(alias='on-surface')
    # Not one of Vuetify's: the background of the 3D view, which the server sets
    viewport: HexColor


THEMES: dict[ThemeName, ThemeColors] = {
    'dark': ThemeColors(
        background='#181818',
        surface='#212121',
        primary='#4a9eff',
        on_background='#dde1ed',
        on_surface='#dde1ed',
        viewport='#181818',
    ),
    'light': ThemeColors(
        background='#f5f5f5',
        surface='#ffffff',
        primary='#1f7ae0',
        on_background='#1c1f28',
        on_surface='#1c1f28',
        viewport='#f5f5f5',
    ),
}


def build_vuetify_themes() -> dict[str, dict[str, Any]]:
    return {
        name: {'dark': name == 'dark', 'colors': colors.model_dump(by_alias=True)}
        for name, colors in THEMES.items()
    }


def get_theme_colors(is_dark_theme: bool) -> ThemeColors:
    return THEMES['dark' if is_dark_theme else 'light']


def convert_hex_to_rgb(color: HexColor) -> tuple[float, float, float]:
    """A color such as `#ff8000` as red, green and blue from 0 to 1, as VTK takes them."""
    red, green, blue = (int(color[start : start + 2], 16) / 255 for start in (1, 3, 5))
    return red, green, blue
