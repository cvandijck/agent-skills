"""The demo's controls. Replace them with yours."""

from collections.abc import Callable

import trame.widgets.vuetify3 as v3
from trame.widgets import html
from trame_server.utils.typed_state import TypedState

from my_app.state import SurfaceState


class LabeledSlider(html.Div):
    def __init__(self, label: str, key: str, max_value: float) -> None:
        super().__init__(classes='labeled-slider')
        with self:
            with html.Div(classes='labeled-slider__header'):
                html.Span(label)
                html.Span(v_text=(f'{key}.toFixed(2)',), classes='mono')
            v3.VSlider(
                v_model=(key,),
                min=0,
                max=max_value,
                step=0.01,
                density='compact',
                hide_details=True,
                raw_attrs=[f'aria-label="{label}"'],
            )


class SurfacePanel(html.Div):
    def __init__(self, state: TypedState[SurfaceState], reset: Callable[[], None]) -> None:
        super().__init__(classes='panel')
        with self:
            html.Div('Surface', classes='section-label')
            LabeledSlider(label='Amplitude', key=state.name.amplitude, max_value=1)
            LabeledSlider(label='Frequency', key=state.name.frequency, max_value=5)
            v3.VSwitch(
                v_model=(state.name.has_edges,),
                label='Edges',
                color='primary',
                density='compact',
                hide_details=True,
            )
            v3.VBtn('Reset', click=reset, variant='outlined', size='small')
