"""The state shared with the browser: a dataclass per part of the UI."""

from dataclasses import dataclass

from trame_server import Server
from trame_server.utils.typed_state import TypedState


@dataclass
class LayoutState:
    is_drawer_open: bool = True
    is_dark_theme: bool = True


@dataclass
class SurfaceState:
    amplitude: float = 0.5
    frequency: float = 2.0
    has_edges: bool = False


class AppState:
    def __init__(self, server: Server) -> None:
        self.layout = TypedState(server.state, LayoutState)
        self.surface = TypedState(server.state, SurfaceState)
