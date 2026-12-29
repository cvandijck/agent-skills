"""The logic of the app, without its widgets."""

from my_app.config import AppConfig
from my_app.controller.surface import SurfaceController
from my_app.controller.view import ViewController
from my_app.render_engine import RenderEngine
from my_app.state import AppState


class AppController:
    """Makes the controllers and connects them; add one per part of the app."""

    def __init__(self, state: AppState, config: AppConfig) -> None:
        self.render_engine = RenderEngine()
        self.view = ViewController(state=state, render_engine=self.render_engine, config=config)
        self.surface = SurfaceController(state=state, view=self.view)
        self.view.fit()
