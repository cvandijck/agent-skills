# State

## Reacting to changes

```python
@state.change('size', 'color')          # any of the two; called with the whole state
def on_look_change(size, color, **_):
    ...
```

- Handlers also run once when the server starts, with the initial values.
- A change from the browser and one from Python run the same handlers. Setting a value to what it was runs none.
- Changes made in a handler are sent together when it ends. An `async` handler sends at the end too: use `with state:` around a change that must show before that.
- `state.x = 1` outside a handler, such as in a task or a thread's callback, needs `with state:` or `state.flush()`.
- Only touch state on the server's event loop, never from another thread.

## Typed state

Prefer a dataclass per part of the page over loose strings: names are checked, and parts can't collide.

```python
from trame_server.utils.typed_state import TypedState

@dataclass
class PlotState:
    size: float = 1.0
    tags: list[str] = field(default_factory=list)

plot = TypedState(server.state, PlotState)
plot.data.size = 2.0                        # read and write in Python
v3.VSlider(v_model=(plot.name.size,))       # the key, for the page
plot.bind_changes({
    plot.name.size: on_size,                          # on_size(size)
    (plot.name.size, plot.name.tags): on_either,      # on_either(size, tags)
})
```

- The real key is `PlotState__size`. A bare `'size'` in an expression or `@state.change` matches nothing, without an error: always go through `.name`, also in f-strings: `f'{plot.name.size} > 1'`.
- Two instances of one dataclass share their keys. Give each a `namespace=`.
- Enums, dates, paths and nested dataclasses are converted; the page sees the enum's value.
- The list rule holds here too: assign `plot.data.tags = [...]`.

## State that stays in the browser

`state.client_only('query', 'is_menu_open')` keeps changes in the browser from being sent: for search text, open menus and panel sizes. The server then never sees them.

## Reserved keys

`trame__title` and `trame__favicon` set the browser tab, and `trame__busy` is true while the server works, such as for a progress bar: `v_show=('trame__busy',)`. `trame__template_error` is the Vue template shown when the connection is lost.

State reaches the page only once it is connected. Before that, the browser shows trame's own title, icon and loader; to replace those, see `references/splash.md` of the `trame:build-app` skill.
