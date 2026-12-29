"""Meshes from NumPy arrays that share memory with VTK, with the checks that VTK leaves out.

A reference to copy from. Run it to see it work: `python polydata.py`.
"""

from collections.abc import Mapping, Sequence

import numpy as np
from vtkmodules.util.numpy_support import numpy_to_vtk
from vtkmodules.util.vtkConstants import VTK_LONG_LONG, VTK_UNSIGNED_LONG_LONG
from vtkmodules.vtkCommonCore import vtkDataArray, vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData


LONG_LONG_TYPES = {np.int64: VTK_LONG_LONG, np.uint64: VTK_UNSIGNED_LONG_LONG}


def build_polydata(
    points: np.ndarray,
    faces: Sequence[np.ndarray],
    point_data: Mapping[str, np.ndarray] | None = None,
) -> vtkPolyData:
    """A mesh that shares the memory of `points` and `point_data`; the faces are copied.

    `faces` holds an array of point numbers per kind of face, with a row per face: triangles in
    one, quads in another. After writing to a shared array, call `mark_changed`.

    Raises:
        ValueError: If an array can't be shared, or does not fit the points.
    """
    if points.ndim != 2 or points.shape[1] != 3:
        raise ValueError(f'Points are a row of 3 per point, not {points.shape}')
    polydata = vtkPolyData()
    vtk_points = vtkPoints()
    vtk_points.SetData(share_array(points))
    polydata.SetPoints(vtk_points)
    polydata.SetPolys(build_cells(faces, num_points=len(points)))
    for name, values in (point_data or {}).items():
        if len(values) != len(points):
            raise ValueError(f'{name!r} has {len(values)} values for {len(points)} points')
        array = share_array(values)
        array.SetName(name)
        polydata.GetPointData().AddArray(array)
    return polydata


def share_array(array: np.ndarray) -> vtkDataArray:
    """A VTK array on the memory of `array`, which VTK would copy if it is not contiguous."""
    if not array.flags.c_contiguous:
        raise ValueError('Only a C-contiguous array can be shared: use np.ascontiguousarray')
    # Left to itself, numpy_to_vtk uses `long` on Linux, which a browser's 32-bit VTK scrambles.
    return numpy_to_vtk(array, array_type=LONG_LONG_TYPES.get(array.dtype.type))


def build_cells(faces: Sequence[np.ndarray], num_points: int) -> vtkCellArray:
    sizes = np.concatenate([np.full(len(rows), rows.shape[1]) for rows in faces])
    connectivity = np.concatenate([rows.ravel() for rows in faces]).astype(np.int64)
    if connectivity.size and not 0 <= connectivity.min() <= connectivity.max() < num_points:
        raise ValueError(f'The faces use points that are not among the {num_points}')
    offsets = np.concatenate([[0], np.cumsum(sizes)]).astype(np.int64)
    cells = vtkCellArray()
    cells.SetData(share_array(offsets), share_array(connectivity))
    return cells


def mark_changed(polydata: vtkPolyData, name: str | None = None) -> None:
    """Tell VTK that NumPy wrote to the points, or to the point data called `name`."""
    if name is None:
        polydata.GetPoints().GetData().Modified()
    else:
        polydata.GetPointData().GetArray(name).Modified()


if __name__ == '__main__':
    points = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [2, 0, 0]], dtype=float)
    quads, triangles = np.array([[0, 1, 2, 3]]), np.array([[1, 4, 2]])
    mesh = build_polydata(points, [quads, triangles], {'height': points[:, 2].copy()})
    print('faces:', mesh.GetNumberOfCells(), 'bounds:', mesh.GetBounds())
    points[4, 0] = 5
    print('after a write:', mesh.GetBounds())
    mark_changed(mesh)
    print('after mark_changed:', mesh.GetBounds())
