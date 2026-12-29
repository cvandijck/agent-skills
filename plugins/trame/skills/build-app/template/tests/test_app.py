import numpy as np
import pytest
from trame.app import get_server

from my_app.app import App
from my_app.ui.splash import TRAME_PAGE_PATH, build_page
from my_app.ui.themes import THEMES


@pytest.fixture
def app(request: pytest.FixtureRequest) -> App:
    # A server per test: trame returns the same one for the same name, state included.
    app = App(server=get_server(request.node.name, client_type='vue3'))
    # Before this, as before a start, state changes run no handlers.
    app.server.state.ready()
    return app


def get_heights(app: App) -> np.ndarray:
    actor = next(iter(app.controller.render_engine.renderer.GetActors()))
    return np.asarray(actor.GetMapper().GetInput().GetPoints().GetData())[:, 2]


def test_amplitude_changes_the_drawn_points(app: App) -> None:
    with app.server.state:
        app.state.surface.data.amplitude = 0.25

    assert get_heights(app).max() == pytest.approx(0.25, abs=0.01)


def test_reset_restores_the_defaults(app: App) -> None:
    with app.server.state:
        app.state.surface.data.amplitude = 0.9
    with app.server.state:
        app.controller.surface.reset()

    assert app.state.surface.data.amplitude == 0.5
    assert get_heights(app).max() == pytest.approx(0.5, abs=0.01)


def test_splash_takes_the_place_of_the_loader_of_trame() -> None:
    """Fails when an upgrade of trame changes the page that the splash goes into."""
    page = build_page(trame_page=TRAME_PAGE_PATH.read_text(encoding='utf-8'), colors=THEMES['dark'])
    assert 'class="splash"' in page
    assert 'loading.tpl' not in page
