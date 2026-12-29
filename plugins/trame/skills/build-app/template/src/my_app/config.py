"""What a deployment can choose, from `MY_APP_*` environment variables."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix='MY_APP_', env_ignore_empty=True)

    default_theme: Literal['dark', 'light'] = 'dark'
    # The most updates of the 3D view per second pushed to the browser.
    max_update_rate: int = Field(default=20, gt=0)
