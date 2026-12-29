"""The demo's logic: the sliders shape the surface. Replace it with yours."""

from my_app.controller.view import ViewController
from my_app.render_engine import SurfaceActor
from my_app.state import AppState, SurfaceState
from my_app.surface import WaveSurface


class SurfaceController:
    def __init__(self, state: AppState, view: ViewController) -> None:
        self._state = state.surface
        self._view = view
        self._surface = WaveSurface()
        self._actor = SurfaceActor(points=self._surface.points, faces=self._surface.faces)
        view.add_actor(self._actor)

        name = self._state.name
        self._state.bind_changes(
            {
                (name.amplitude, name.frequency): self._on_shape_change,
                name.has_edges: self._on_edges_change,
            }
        )
        self._on_shape_change(
            amplitude=self._state.data.amplitude, frequency=self._state.data.frequency
        )

    def reset(self) -> None:
        """Back to the defaults; the change handlers do the rest."""
        defaults = SurfaceState()
        self._state.data.amplitude = defaults.amplitude
        self._state.data.frequency = defaults.frequency

    def _on_shape_change(self, amplitude: float, frequency: float) -> None:
        self._surface.update(amplitude=amplitude, frequency=frequency)
        self._actor.mark_points_changed()
        self._view.update()

    def _on_edges_change(self, has_edges: bool) -> None:
        self._actor.GetProperty().SetEdgeVisibility(has_edges)
        self._view.update()
