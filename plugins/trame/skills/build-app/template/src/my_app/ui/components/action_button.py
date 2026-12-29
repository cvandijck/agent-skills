"""An icon button with a tooltip that is also its accessible name."""

from collections.abc import Callable
from typing import Any

import trame.widgets.vuetify3 as v3


class ActionButton(v3.VBtn):
    """`label` is a client-side expression, so quote a fixed text: `"'Fit view'"`."""

    def __init__(self, icon: str, label: str, click: Callable | str, **kwargs: Any) -> None:
        super().__init__(
            icon=True,
            variant='text',
            click=click,
            classes='action-btn',
            # trame drops a keyword it does not know, such as aria_label.
            raw_attrs=[f':aria-label="{label}"'],
            **kwargs,
        )
        with self:
            v3.VIcon(icon)
            v3.VTooltip(text=(label,), activator='parent', location='bottom')
