# Rendering

## OpenGL, with or without a display

`import vtkmodules.vtkRenderingOpenGL2` makes `vtkRenderWindow()` return a class that can draw. On Linux it picks one when it is created: X11 if there is a display, else EGL, else OSMesa, which draws in software.

- With none of them it prints warnings, and `Render()` then **crashes the process** (a segmentation fault, no exception). Building the scene without rendering is fine, though it still needs `libx11-6`.
- On a server or in CI, install `libegl1` or `libosmesa6`. Off-screen rendering does not remove that need.
- `VTK_DEFAULT_OPENGL_WINDOW=vtkOSOpenGLRenderWindow` (or `vtkEGLRenderWindow`) forces one, set before the window is made. Do so in tests for the same pixels everywhere.
- `python -c "import vtkmodules.vtkRenderingOpenGL2 as g; from vtkmodules.vtkRenderingCore import vtkRenderWindow as w; print(w().GetClassName())"` shows what is picked.

## Three ways to draw

| | Window | Drawn by |
|---|---|---|
| Interactive | `interactor.Initialize()`, `Render()`, `interactor.Start()`, which blocks | this machine |
| Off screen | `SetOffScreenRendering(True)` before the first `Render()`; no `Start()` | this machine |
| In a browser, such as with trame-vtklocal | never `Render()` | the browser, from a copy of the scene |

Keep the choice in one place, such as a small class with the renderer, window and interactor, so that the rest of the code builds the same scene for all three.

To get an image: `vtkWindowToImageFilter`, with `ReadFrontBufferOff()`, after `Render()`.

## Scenes that a browser draws

What `Render()` would do does not happen, and the browser runs a 32-bit VTK:

- Add a light and call `renderer.AutomaticLightCreationOff()`: VTK makes its default light at the first `Render()`.
- Call `ResetCamera()` once the scene has something in it, and `ResetCameraClippingRange()` after it changes size, or parts are cut off.
- 64-bit integers of the types `long` and `vtkIdType` arrive scrambled; in cells, that looks like spikes. It does not show when the server runs on Windows. Convert NumPy's as `long long` ([numpy.md](numpy.md)), and call `cells.ConvertTo32BitStorage()` on cells of filters that give `vtkIdTypeArray`, such as `vtkCutter`.
- Observers in Python don't see the user's mouse and keys.

## Look and speed

- `vtkInteractorStyleTrackballCamera` is what people expect of a mouse; the default is another. `vtkInteractorStyleMultiTouchCamera` adds touch.
- For smooth shading, compute normals (`vtkPolyDataNormals`). It duplicates points at sharp edges unless `SplittingOff()`, so point numbers change.
- `SetMultiSamples(8)` smooths edges. Transparent surfaces that overlap need `renderer.UseDepthPeelingOn()`.
- Each actor costs. Draw many equal shapes with one `vtkGlyph3DMapper`, and many points with one actor.
- Sizes of points, lines and text are in pixels of the window, so they look smaller on a dense screen.
- To move or scale a shape, change the actor (`SetPosition`, `SetScale`), not its points.
