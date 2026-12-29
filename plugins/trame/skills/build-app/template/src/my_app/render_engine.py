"""The VTK scene that the server fills and the browser draws."""

from collections.abc import Sequence

import numpy as np

# Registers the OpenGL classes; without it vtkRenderWindow is an empty base class.
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
from vtkmodules.util.numpy_support import numpy_to_vtk
from vtkmodules.util.vtkConstants import VTK_LONG_LONG
from vtkmodules.vtkCommonCore import vtkDataArray, vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkInteractionStyle import vtkInteractorStyleMultiTouchCamera
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkLight,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)


def ndarray_to_vtkarray(array: np.ndarray) -> vtkDataArray:
    """A VTK array on the memory of `array`. Convert every array through this function.

    Raises:
        ValueError: If the array is not C-contiguous: VTK would silently copy it.
    """
    if not array.flags.c_contiguous:
        raise ValueError('VTK can only share a C-contiguous array')
    # The browser's 32-bit VTK scrambles 64-bit integers of the type `long`, VTK's choice on Linux.
    return numpy_to_vtk(array, array_type=VTK_LONG_LONG if array.dtype == np.int64 else None)


class RenderEngine:
    """Renderer, window and interactor. Never calls `Render()`, which crashes without a display."""

    def __init__(self) -> None:
        self.renderer = vtkRenderer()
        # VTK adds its own light only at the first Render(), which never comes here.
        self.renderer.AutomaticLightCreationOff()
        light = vtkLight()
        light.SetLightTypeToHeadlight()
        self.renderer.AddLight(light)

        self.render_window = vtkRenderWindow()
        self.render_window.SetMultiSamples(8)
        self.render_window.AddRenderer(self.renderer)
        self.interactor = vtkRenderWindowInteractor()
        # Trackball with the mouse, and pinch, pan and twist on touch screens
        self.interactor.SetInteractorStyle(vtkInteractorStyleMultiTouchCamera())
        self.interactor.SetRenderWindow(self.render_window)

    def fit_camera(self) -> None:
        self.renderer.ResetCamera()

    def set_camera(
        self,
        position: Sequence[float],
        focal_point: Sequence[float],
        view_up: Sequence[float],
        parallel_scale: float,
    ) -> None:
        camera = self.renderer.GetActiveCamera()
        camera.SetPosition(*position)
        camera.SetFocalPoint(*focal_point)
        camera.SetViewUp(*view_up)
        camera.SetParallelScale(parallel_scale)
        self.renderer.ResetCameraClippingRange()


class SurfaceActor(vtkActor):
    """Draws points and faces; the points share the memory of the NumPy array."""

    def __init__(self, points: np.ndarray, faces: np.ndarray) -> None:
        self._points = vtkPoints()
        self._points.SetData(ndarray_to_vtkarray(points))
        cells = vtkCellArray()
        cells.SetData(faces.shape[1], ndarray_to_vtkarray(faces.ravel()))
        polydata = vtkPolyData()
        polydata.SetPoints(self._points)
        polydata.SetPolys(cells)
        mapper = vtkPolyDataMapper()
        mapper.SetInputData(polydata)
        self.SetMapper(mapper)

    def mark_points_changed(self) -> None:
        """Call after writing to the points: VTK can't see a change made through NumPy."""
        self._points.GetData().Modified()
