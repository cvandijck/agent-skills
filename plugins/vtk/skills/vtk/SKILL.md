---
name: vtk
description: Use VTK from Python - NumPy arrays in and out of VTK with shared memory, data layout, rendering and OpenGL with or without a display, and looking up the API. Use when writing or debugging code that imports vtk or vtkmodules.
---

# VTK from Python

## Look up the API

VTK has thousands of classes, and names or signatures from memory are often wrong. In order of preference:

1. **The VTK MCP server**, when its tools (`vtk_get_class_info`, `vtk_search_classes`, `validate_vtk_code`, ...) are available: search a class by what it does, read a signature, and check a script before running it. If they are not, [mcp.md](references/mcp.md) says how the owner can add them; carry on without.
2. **The installed version itself**: `help(vtkCutter.SetCutFunction)`, or `vtkmodules/<module>.pyi` in the site-packages for a whole class.
3. The [examples](https://examples.vtk.org/site/Python/) for how classes work together.

## Rules that prevent most bugs

- **Import from `vtkmodules`**, not `vtk`: `from vtkmodules.vtkFiltersSources import vtkSphereSource`. It loads only what is used.
- **Rendering needs two more imports**, for what they register: `import vtkmodules.vtkRenderingOpenGL2` always, and `import vtkmodules.vtkInteractionStyle` with an interactor. Keep them with `# noqa: F401`. Without the first, nothing is drawn and nothing complains.
- **`Render()` crashes the process on a machine without a display or a software renderer.** See [rendering.md](references/rendering.md).
- **Keep a source in a variable** until it is connected: `mapper.SetInputConnection(vtkSphereSource().GetOutputPort())` crashes, as the source is gone before the mapper has it.
- **Changing NumPy data does not tell VTK**: call `Modified()` on the array.
- **VTK does not raise.** A filter or reader that fails prints an error and returns empty output. Add an observer for `ErrorEvent`, or check the output.
- **A misspelled property is a new Python attribute**: `property.colr = ...` passes silently. The `Set...` methods do raise.

## References

- [numpy.md](references/numpy.md): arrays that share memory, data types, the layout of points, cells and volumes, and `Modified()`
- [rendering.md](references/rendering.md): OpenGL and headless machines, drawing off screen, lights and camera, scenes that a browser draws
- [mcp.md](references/mcp.md): adding the VTK MCP server
- `scripts/polydata.py`: a mesh from NumPy arrays that shares its points, with the checks VTK leaves out. Copy what you need.

Checked with VTK 9.7. Much of the NumPy interface is newer than most examples and answers online.
