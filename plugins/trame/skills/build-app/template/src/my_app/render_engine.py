"""The VTK scene that the server fills and the browser draws."""

from collections.abc import Sequence

import numpy as np

# Registers the OpenGL classes; without it vtkRenderWindow is an empty base class.
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
from vtkmodules.util.numpy_support import numpy_to_vtk
from vtkmodules.vtkCommonCore import vtkPoints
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
        self._points.SetData(numpy_to_vtk(points))
        offsets = np.arange(0, faces.size + 1, faces.shape[1])
        cells = vtkCellArray()
        cells.SetData(numpy_to_vtk(offsets), numpy_to_vtk(faces.ravel()))
        # NumPy's 64-bit integers arrive scrambled in the browser's 32-bit VTK.
        cells.ConvertTo32BitStorage()
        polydata = vtkPolyData()
        polydata.SetPoints(self._points)
        polydata.SetPolys(cells)
        mapper = vtkPolyDataMapper()
        mapper.SetInputData(polydata)
        self.SetMapper(mapper)

    def mark_points_changed(self) -> None:
        """Call after writing to the points: VTK can't see a change made through NumPy."""
        self._points.GetData().Modified()
