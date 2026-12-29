# NumPy and VTK

## Two interfaces

```python
from vtkmodules.util import data_model              # NumPy on VTK's own classes
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy     # array by array

mesh = data_model.PolyData()                        # is a vtkPolyData
mesh.points = data_model.Points(data=points)        # (N, 3)
mesh.polys = data_model.CellArray(offsets=offsets, connectivity=connectivity)
mesh.point_data['height'] = heights                 # set
np.asarray(mesh.point_data['height'])               # get, a view
np.asarray(mesh.points.data)
```

`data_model` is the shorter one, and also works on objects from filters and readers. `numpy_support` gives control over copying and types.

## Sharing memory

Both share memory by default, in both directions: writing to the NumPy array changes what VTK reads. VTK keeps the array alive, and a view keeps VTK's memory alive.

- **Only C-contiguous arrays are shared.** Of others, such as `array.T` or `array[:, ::2]`, VTK gets a copy, silently. Later writes then do nothing. Check `array.flags.c_contiguous` when sharing matters.
- `numpy_to_vtk(array, deep=True)` copies. Do so when the array is reused for something else.
- `vtk_to_numpy` is a view: `.copy()` it before the filter runs again, if the values must stay.
- Assign into the array (`points[:] = new`), not to the name (`points = new`), which makes another array.

## Telling VTK

Pipelines and views look at modified times, which a write through NumPy leaves as they were:

```python
points[:, 2] = heights
mesh.GetPoints().GetData().Modified()     # or the changed data array
```

Without it, filters return their old output, and `GetBounds()` its old values.

## Types

| NumPy | VTK | |
|---|---|---|
| `float32`, `float64` | the same | `float32` halves what is stored and sent; VTK's own sources use it |
| `bool` | raises `TypeError` | use `uint8` |
| `int64` | `long` on Linux, `long long` on Windows | a 32-bit browser reads `long` scrambled: pass `array_type=VTK_LONG_LONG` (`vtkmodules.util.vtkConstants`) |

Convert all arrays through one function of your own, which chooses the type and refuses what can't be shared, such as `share_array` in `scripts/polydata.py`. `data_model` has no say over the type.

## Layout

- **Points**: (N, 3), one row each.
- **Cells**: `connectivity` lists the point numbers of all cells in a row; `offsets` says where each begins, and ends with the total. For M triangles: `connectivity = triangles.ravel()` and `offsets = np.arange(0, 3 * M + 1, 3)`. So triangles and quads can be mixed.
- **Cell data** follows VTK's order: all vertices, then lines, polygons and strips, whatever order they were added in.
- **Volumes**: x runs fastest. An array of a `vtkImageData` with dimensions (nx, ny, nz) has shape `(nz, ny, nx)`: pass `volume.ravel()`, and read with `.reshape(nz, ny, nx)`.
- **A 4 x 4 matrix**: `vtkMatrix4x4.DeepCopy(matrix.ravel())`.

## No checks

VTK trusts its input. A cell that names a point that does not exist crashes, or reads other memory. An array of the wrong length in `point_data[name] = array` is repeated for every point, without an error. Check both when the data comes from outside; `scripts/polydata.py` does.

An array set this way is not the active one, which mappers and many filters use: `mesh.GetPointData().SetActiveScalars('height')`.
