# Debugging

Look in two places: the server's output for Python, and the browser's console for the page. `scripts/check_page.py` prints the second.

| Symptom | Likely cause |
|---|---|
| Blank page, `Unexpected token` or a compile error in the console | One broken expression. Look for double quotes inside it. |
| An attribute or event does nothing | trame dropped the keyword. Look for it in `print(layout.html)`, and use `raw_attrs`. |
| `Property ... is not defined` | A key that is not in state: a typo, or a bare name where `TypedState` has a prefixed one. |
| The page shows an old value | State changed in a task without `with state:`, or a list changed in place. |
| A change handler never runs | It listens to another key, or the browser writes `key[0]`. |
| A handler runs twice | The widget both writes state and calls Python. |
| The 3D view does not change | No `view.update()`, or data changed through NumPy without `Modified()`. |
| The 3D view is empty | Its parent has no height, there is no light, or the camera was never reset. |
| The page freezes | Slow work on the event loop. |
| Old behavior after a fix | An older server still runs on that port. |

`405 (Method Not Allowed)` in the console at the start is harmless: the page asks for a launcher, and there is none.

To find a broken expression, leave out half of the layout until the page shows, and halve again.

## Restart to see a change

The template, the inlined CSS and the handlers are made at startup. Stop the old process and start again: `my-app --server --port 8081`. `--hot-reload` reloads the code of some handlers, but not the page.

## Checking the page

```console
python scripts/check_page.py http://localhost:8081 page.png --size 390x844
```

It needs Playwright and a Chromium. For more, such as pressing buttons, copy it and drive the real controls (`page.get_by_role('button', name='Reset').click()`), then look at the screenshot: state can be right while the page is not. Two things to know:

- A second page on the same server gets the state that the first one left. Restart between runs.
- A 3D view draws some seconds after its canvas appears, more on a machine without a GPU.
