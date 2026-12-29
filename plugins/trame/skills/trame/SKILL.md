---
name: trame
description: How trame, the Python web framework, works. Use when reading, writing or debugging trame code - state, widget bindings, events, Vuetify widgets, a VTK view in the page - or when a trame page is blank or does not update.
---

# trame

A trame app is a Python server and a Vue page that share one **state**. Python widgets only generate a Vue template, once, when the layout is built; from then on the page changes because state changes.

So for every value in a widget, know where it runs:

| In Python | Becomes | Runs in |
|---|---|---|
| `label='Size'` | a fixed attribute | nowhere |
| `disabled=('!name',)` | `:disabled="!name"` | the browser, again whenever `name` changes |
| `v_model=('size', 5)` | `v-model="size"`, and sets `size` to 5 unless it exists | both ways |
| `click='size = 5'` | `@click="size = 5"` | the browser |
| `click=self.reset`, `click=(self.pick, '[$event]')` | a call to the server | Python |

A tuple means "this is a JavaScript expression". A plain string in its place is the text itself, except on events and on Vue's own `v_...` attributes, which are always expressions.

## Rules that prevent most bugs

- **Replace lists and dicts in state, don't change them.** `state.items = [*state.items, new]`. After an in-place change, nothing happens until `state.dirty('items')`.
- **A handler listens to a whole key.** `items[2] = 5` in the browser does not reach a handler of `items`; assign `items` there too.
- **State holds plain JSON values.** Keep arrays, VTK objects and models in Python attributes.
- **One path per event**: a state write that a change handler picks up (sliders, fields), or a call to Python (buttons). With both, the work runs twice.
- **In a background task, change state inside `with state:`**, or the page never hears of it.
- **trame drops keywords that a widget does not know**, silently: `aria_label=...` and `role=...` vanish. Pass those as `raw_attrs=['aria-label="Close"']`.
- **Use single quotes inside expressions.** A double quote ends the attribute, and one broken expression blanks the whole page.
- **One process is one state**: every browser on it sees the same app. Separate users need a process each.

## References

Read the one that the work touches:

- [state.md](references/state.md): change handlers, `TypedState`, browser-only state, when state is sent
- [bindings.md](references/bindings.md): slots, loops, events with arguments, a slider per list item, scripts and CSS
- [views.md](references/views.md): a VTK scene in the page: which view to use, updates, the camera
- [tasks-and-files.md](references/tasks-and-files.md): slow work, progress, uploads, downloads
- [debugging.md](references/debugging.md): a blank page, no update, stale code; checking a page with a real browser

`scripts/check_page.py` opens a running app in a browser, prints its errors and takes a screenshot. Run it after a change to the page: Python raises nothing for a broken template.

## Looking things up

Read the installed package rather than guessing: `trame_client/widgets/html.py` and `trame_vuetify/widgets/vuetify3.py` list each widget's attributes and events, and `print(layout.html)` shows the template. For a widget's behavior, use the [Vuetify 3 docs](https://vuetifyjs.com/en/components/all/) and write `kebab-case` props in `snake_case`. For the rest, the [trame guide](https://kitware.github.io/trame/guide/) and its [examples](https://github.com/Kitware/trame/tree/master/examples).

Written for trame 4 with `client_type='vue3'`, its default. Trame 4 can also drive React (`client_type='react'`), which binds differently: see its [guide](https://kitware.github.io/trame/guide/react/).

To start a new app or structure one, use the `trame:build-app` skill.
