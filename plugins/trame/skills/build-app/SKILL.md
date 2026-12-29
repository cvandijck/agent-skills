---
name: build-app
description: Christophe's baseline for apps on trame - a starter template, project structure, layout, styling and Docker image. Use to start a new trame app, or to decide where code, state, CSS or deployment files go in one.
---

# Build an app on trame

`template/` is a small app that works: a splash screen, a title bar with a theme switch, a drawer with controls, a 3D view the browser draws, tests and a Docker image with a process per user. Start from it, so that a new app shows something real within minutes.

It is a baseline, not a mold. Leave out what the app does not need, and when an app has a better way for its case, take it and say why. An existing app keeps its own conventions.

For how trame itself works, use the `trame:trame` skill, and for VTK the `vtk:vtk` skill.

## Start a new app

1. **Know what the app shows**: its data, its main view, and what a user changes. Ask only for what the request leaves open.
2. **Copy** `template/` into the project's repository: keep its `pyproject.toml`, tooling and docs, and merge the dependencies in. For a new repository, propose to make it from [cookiecutter-python](https://github.com/cvandijck/cookiecutter-python) first, which brings the tooling and way of working.
3. **Rename** `my_app`, `my-app`, `MY_APP_` and `My App` everywhere, the folder under `src/`, `docker/` and `Dockerfile` included. Done when `grep -rniE 'my.?app' .` finds nothing.
4. **Run it** before changing more: `uv sync`, `uv run <name>`, and look at the page.
5. **Replace the demo**, which is `surface.py`, `controller/surface.py`, `ui/components/surface_panel.py`, `SurfaceActor` and `SurfaceState`. The two logos in `ui/assets/icons/` are placeholders too. Without 3D, also remove `render_engine.py`, `controller/view.py` and the VTK dependencies.
6. **Check it in a browser** with `scripts/check_page.py` of the `trame:trame` skill, in both themes, and at phone size if the app is for phones.

Commit `uv.lock`: the image installs from it.

## How the parts fit

```text
ui/  ->  controller/  ->  the domain (plain Python and NumPy)
  \        |        \
   state.py          render_engine.py (VTK)
```

- **The domain** knows neither trame nor VTK, so it runs in a script or a test.
- **Controllers** hold the logic: they react to state, call the domain, and update the scene.
- **The UI** only builds widgets, from state keys and the controllers' methods.
- **State** is a small typed dataclass per part of the page. It describes the page; the data stays in Python.
- **The view controller** alone pushes the scene to the browser. Others change the scene and call its `update()`.

## References

- [structure.md](references/structure.md): where things go as the app grows, settings, tests
- [layout-and-styling.md](references/layout-and-styling.md): the page, components, CSS, themes, small screens
- [splash.md](references/splash.md): the splash screen, the browser tab's title and icon, the screen for a lost connection
- [docker.md](references/docker.md): the image, a process per user, what to change in it
