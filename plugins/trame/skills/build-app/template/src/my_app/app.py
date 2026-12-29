"""Puts the app together: server, state, logic, then the page."""

from trame.app import get_server
from trame_server import Server

from my_app.config import AppConfig
from my_app.controller import AppController
from my_app.state import AppState
from my_app.ui.layout import AppLayout
from my_app.ui.splash import add_splash_route


class App:
    def __init__(self, config: AppConfig | None = None, server: Server | None = None) -> None:
        self.config = config or AppConfig()
        self.server = server or get_server(client_type='vue3')
        self.state = AppState(self.server)
        self.controller = AppController(state=self.state, config=self.config)
        self.layout = AppLayout(
            server=self.server, config=self.config, state=self.state, controller=self.controller
        )
        add_splash_route(server=self.server, default_theme=self.config.default_theme)
