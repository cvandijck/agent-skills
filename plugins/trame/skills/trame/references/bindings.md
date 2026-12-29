# Bindings

```python
import trame.widgets.vuetify3 as v3
from trame.widgets import client, html
```

## Text, classes, style

```python
html.Span('{{ count }} items')
html.Span(v_text=('size.toFixed(2)',))
html.Div(classes=("['row', { 'row--active': id === active_id }]",))
html.Div(style=("{ width: width + 'px' }",))
```

`v_if` removes an element; `v_show` hides it. Use `v_show` for what is costly to rebuild, such as a 3D view.

## Loops and slots

```python
with v3.VListItem(v_for='item in items', key='item.id', click=(self.open, '[item.id]')):
    html.Span('{{ item.name }}')

with v3.VMenu():
    with v3.Template(v_slot_activator='{ props }'):
        v3.VBtn('Open', v_bind='props')
    ...
```

A Python loop builds a fixed number of widgets when the layout is built. Use `v_for` when the number follows state.

## Events

```python
click=self.reset                                  # no arguments
click=(self.pick, '[item.id, $event.shiftKey]')   # a JavaScript list of arguments
click='is_open = !is_open'                        # in the browser only
update_modelValue='size = $event'                 # Vuetify's "value changed" event
```

- Only send plain values: `$event` itself is a browser object, except where Vuetify passes the new value in it.
- For an event with a modifier, or one that trame does not know on that widget, write Vue: `raw_attrs=['@keydown.enter="submit = true"']`.
- To call Python from inside an expression or a script, register it: `name = server.trigger_name(function)`, then `trigger('name', [arguments])`, which returns a promise of the result.

## A control per item of a list

`v_model=('values[0]',)` changes the item without telling the server's handler of `values`. Read the item, and write the list:

```python
v3.VSlider(
    model_value=(f'{key}[{index}]',),
    update_modelValue=f'{key} = {key}.map((v, i) => i === {index} ? $event : v)',
)
```

`index` can also be the variable of a `v_for`.

## Sliders and typed numbers

- A slider's `end` event, for work to do once it rests, comes only from a pointer. For the keyboard, add `raw_attrs=['@keyup.arrow-left.arrow-right.arrow-up.arrow-down.home.end.page-up.page-down="..."']`.
- An input bound to state loses what is being typed when anything else on the page changes, as the old value is drawn over it. Then set its value when it mounts and after a change, instead of binding it.

## Your own components

Subclass a widget, and build the children in `with self:`. Take state keys as arguments, so the component works for any state.

```python
class LabeledValue(html.Div):
    def __init__(self, label: str, key: str) -> None:
        super().__init__(classes='labeled-value')
        with self:
            html.Span(label)
            html.Span(v_text=(key,))
```

## CSS and JavaScript

- `client.Style(css)` and `client.Script(js)` inside the layout add them to the page.
- A script reaches the app through `window.trame.state.get(key)`, `.set(key, value)`, `window.trame.trigger(name, [arguments])` and `window.trame.refs[ref]`.
- `client.ClientTriggers(mounted='...')` runs an expression when the page is ready.
- Keep more than a line of JavaScript out of expressions: put a function on `window.trame.utils.my_app = {...}` in a script, and call `utils.my_app.save()`.
