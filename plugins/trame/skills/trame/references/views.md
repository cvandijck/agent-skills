# A VTK scene in the page

| View | Who draws | Choose it when |
|---|---|---|
| `vtklocal.LocalView` (trame-vtklocal) | the browser, with VTK compiled to WebAssembly | the default: smooth to turn, the server needs no GPU or OpenGL, and VTK widgets work |
| `vtk.VtkRemoteView` (trame-vtk), or trame-rca | the server, which sends images | the data is too large to send, or must not leave the server; the server needs OpenGL |
| `vtk.VtkLocalView` (trame-vtk) | the browser, with vtk.js | the browser can't run WebAssembly; it supports only part of VTK |

The rest is about `vtklocal.LocalView`.

```python
view = vtklocal.LocalView(
    render_window,
    render_on_init=False,      # or the server renders once, which crashes without OpenGL
    throttle_rate=20,          # updates per second for update_throttle
    end_interaction=(self.copy_camera, '[$event]'),
)
```

Its parent needs a height, or the view has none. The first start downloads VTK's browser build from `gitlab.kitware.com`; to do that ahead, such as in an image: `python -m trame_vtklocal.wasm download`.

## Updates

After changing VTK objects, send them: nothing is automatic.

- `view.update()` sends what changed: VTK's modified times decide, so mark data changed through NumPy with `Modified()`.
- `view.update_throttle()` does so at most `throttle_rate` times a second. Use it in handlers of sliders. It needs the running event loop: while the app is being built, call `update()`.
- The cost of an update grows with the number of VTK objects as well as the size of the arrays. Draw a hundred markers with one actor, not a hundred.
- Reuse actors, lights and arrays rather than making new ones on every step of a drag.

## The camera

The browser turns its own camera, and Python's stays where it was. The next push of a camera that Python changed undoes what the user did. So:

- Copy the browser's camera to Python in `end_interaction`. It sends the state of every camera, so pick the one whose `Id` is `view.get_wasm_id(renderer.GetActiveCamera())`; others belong to widgets.
- Change the camera in Python, then `view.update(push_camera=True)`.

The template of the `trame:build-app` skill has both, in `controller/view.py`.

## What the browser does not do as you expect

- **Cells scramble** into spikes when their arrays are 64-bit `long` or `vtkIdType`, as those made from NumPy on Linux are and those of some filters, such as `vtkCutter`. Convert NumPy arrays with `array_type=VTK_LONG_LONG`, and call `cells.ConvertTo32BitStorage()` on those of a filter.
- **No default light**: turn off `AutomaticLightCreation` and add a light.
- **Python observers** on the interactor don't run: the interaction is in the browser. Use the view's events, or JavaScript.
- **VTK widgets**, such as orientation axes, need `view.register_vtk_object(widget)`.
- **Sizes in pixels**, such as of points, lines and text, are in the screen's pixels: multiply by `window.devicePixelRatio` for equal sizes everywhere.
- **A new size** is drawn only 100 ms after the last change, and the old frame is stretched until then. The CSS of the template (`viewport.css`) keeps its proportions.
- **Touch**: use `vtkInteractorStyleMultiTouchCamera` for pinch and pan, and the CSS `touch-action: none` on the canvas.
