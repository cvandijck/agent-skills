# Structure

```text
src/my_app/
  __main__.py          the command; trame adds --port, --host and --server
  app.py               puts it together: server, state, controllers, page
  config.py            what a deployment sets, from MY_APP_* variables
  state.py             a dataclass per part of the page
  surface.py           the domain
  render_engine.py     the VTK scene
  controller/          the logic: one class per part, and one that connects them
  ui/layout.py         the page: only where things go
  ui/components/       a widget class per panel, toolbar or repeated piece
  ui/themes.py         the palettes
  ui/style.py          puts the CSS files in the page
  ui/assets/           css, and js and icons when there are any
```

The order in `app.py` matters: state exists before the controllers that listen to it, and controllers before the widgets that call them.

## As the app grows

Split when a file does two jobs, not in advance:

- **The domain** becomes a package. When it is worth using without the app, keep trame, VTK and `app` imports out of it, and let a lint rule guard that (Ruff's `flake8-tidy-imports`). Put conversions between the domain and VTK in one module.
- **A new panel** is a component, a dataclass for its state, and a controller if it has logic. When `state.py` gets long, move each dataclass beside its component.
- **Controllers call each other through what they are given**: pass a controller or a callback to the constructor. The one `AppController` connects them.
- **Scripts** go in `ui/assets/js/`, as functions that get their state keys as arguments rather than have them written in.
- **Things in the scene** get a class each that keeps its actors, as `SurfaceActor` does. With many, keep them by name, so that they can be found, replaced and removed.

## Settings

`config.py` is for what differs between deployments: limits, addresses, defaults. What a user changes is state, and what nobody changes is a constant beside its use. Use `SecretStr` for secrets, and don't put them in the image.

## Tests

`tests/test_app.py` shows the pattern: build the app on a server of its own name, call `server.state.ready()`, change state inside `with server.state:`, and check the result. No browser or display is needed, as the server never draws.

Test the domain directly and most logic this way. Keep a few browser tests for what only exists there: scripts, and one that opens the app and sees no errors.
