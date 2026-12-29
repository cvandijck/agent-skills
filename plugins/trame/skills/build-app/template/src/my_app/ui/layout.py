"""The page: title bar, drawer with the controls, and the 3D view with its toolbar."""

import trame.widgets.vuetify3 as v3
from trame.ui.vuetify3 import VAppLayout
from trame.widgets import client, html, vtklocal
from trame_server import Server

from my_app.config import AppConfig
from my_app.controller import AppController
from my_app.state import AppState
from my_app.ui.components.action_button import ActionButton
from my_app.ui.components.surface_panel import SurfacePanel
from my_app.ui.splash import build_closed_template
from my_app.ui.style import TITLE, read_logo_uri, read_stylesheet
from my_app.ui.theme_storage import apply_stored_theme, build_theme_script, toggle_theme
from my_app.ui.themes import build_vuetify_themes


class AppLayout(VAppLayout):
    def __init__(
        self, server: Server, config: AppConfig, state: AppState, controller: AppController
    ) -> None:
        theme = {'defaultTheme': config.default_theme, 'themes': build_vuetify_themes()}
        super().__init__(server, vuetify_config={'theme': theme})
        layout = state.layout.name
        server.state.trame__title = TITLE
        server.state.trame__favicon = read_logo_uri()
        server.state.trame__template_error = build_closed_template(layout.is_dark_theme)

        with self:
            client.Style(read_stylesheet())
            build_theme_script()
            client.ClientTriggers(mounted=apply_stored_theme(layout.is_dark_theme))
            with v3.VAppBar(density='compact', flat=True, border=True):
                ActionButton(
                    icon='mdi-menu',
                    label=f"{layout.is_drawer_open} ? 'Hide the panel' : 'Show the panel'",
                    click=f'{layout.is_drawer_open} = !{layout.is_drawer_open}',
                )
                v3.VToolbarTitle(TITLE)
                v3.VSpacer()
                ActionButton(
                    icon='mdi-theme-light-dark',
                    label=f"{layout.is_dark_theme} ? 'Light theme' : 'Dark theme'",
                    click=toggle_theme(layout.is_dark_theme),
                )
            # Under the breakpoint the drawer lies over the page, and a press beside it closes it.
            with v3.VNavigationDrawer(
                v_model=(layout.is_drawer_open,), width=300, mobile_breakpoint='sm'
            ):
                SurfacePanel(state=state.surface, reset=controller.surface.reset)
            with v3.VMain(), html.Div(classes='workspace'):
                with html.Div(classes='viewport'):
                    view = vtklocal.LocalView(
                        controller.render_engine.render_window,
                        # The server may have no display to draw on; the browser draws.
                        render_on_init=False,
                        throttle_rate=config.max_update_rate,
                        end_interaction=(controller.view.copy_browser_camera, '[$event]'),
                    )
                    controller.view.register_view(view)
                with html.Div(classes='viewport-toolbar'):
                    ActionButton(
                        icon='mdi-fit-to-screen-outline',
                        label="'Fit view'",
                        click=controller.view.fit,
                    )
