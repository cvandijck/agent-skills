"""The 3D view: its camera and background, and the pushes to the browser."""

import asyncio
from typing import Any

from trame.widgets import vtklocal
from vtkmodules.vtkRenderingCore import vtkProp

from my_app.config import AppConfig
from my_app.render_engine import RenderEngine
from my_app.state import AppState
from my_app.ui.themes import convert_hex_to_rgb, get_theme_colors


class ViewController:
    """Others change the scene and call `update` to show it."""

    def __init__(self, state: AppState, render_engine: RenderEngine, config: AppConfig) -> None:
        self._render_engine = render_engine
        self._view: vtklocal.LocalView | None = None
        state.layout.data.is_dark_theme = config.default_theme == 'dark'
        state.layout.bind_changes({state.layout.name.is_dark_theme: self._on_theme_change})
        self._on_theme_change(state.layout.data.is_dark_theme)

    def register_view(self, view: vtklocal.LocalView) -> None:
        self._view = view

    def add_actor(self, actor: vtkProp) -> None:
        self._render_engine.renderer.AddViewProp(actor)

    def update(self) -> None:
        """Send what changed to the browser, at most `max_update_rate` times a second."""
        self._render_engine.renderer.ResetCameraClippingRange()
        if self._view is None:
            return
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            # The throttle needs the server's event loop, which does not run yet.
            self._view.update()
        else:
            self._view.update_throttle()

    def fit(self) -> None:
        """Fit the scene in view, keeping the camera's direction."""
        self._render_engine.fit_camera()
        if self._view is not None:
            self._view.update(push_camera=True)

    def copy_browser_camera(self, camera_states: list[dict[str, Any]]) -> None:
        """Take over the browser's camera, or the next push would undo a person's rotation."""
        if self._view is None:
            return
        # The browser sends every camera, also those of widgets such as orientation axes.
        camera_id = self._view.get_wasm_id(self._render_engine.renderer.GetActiveCamera())
        for camera_state in camera_states:
            if camera_state.get('Id') == camera_id:
                self._render_engine.set_camera(
                    position=camera_state['Position'],
                    focal_point=camera_state['FocalPoint'],
                    view_up=camera_state['ViewUp'],
                    parallel_scale=camera_state['ParallelScale'],
                )

    def _on_theme_change(self, is_dark_theme: bool) -> None:
        color = convert_hex_to_rgb(get_theme_colors(is_dark_theme).viewport)
        self._render_engine.renderer.SetBackground(*color)
        self.update()
