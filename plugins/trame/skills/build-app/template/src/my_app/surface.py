"""The domain: plain NumPy, without trame or VTK, so it is easy to test. Replace it with yours."""

import numpy as np


class WaveSurface:
    """A grid of points whose heights are a wave; `update` changes `points` in place."""

    def __init__(self, size: int = 60) -> None:
        axis = np.linspace(-1.0, 1.0, size)
        x, y = np.meshgrid(axis, axis)
        self.points = np.column_stack([x.ravel(), y.ravel(), np.zeros(x.size)])
        corners = np.arange(size * size).reshape(size, size)
        # The four corners of each face, counterclockwise
        self.faces = np.stack(
            [corners[:-1, :-1], corners[:-1, 1:], corners[1:, 1:], corners[1:, :-1]], axis=-1
        ).reshape(-1, 4)

    def update(self, amplitude: float, frequency: float) -> None:
        radius = np.hypot(self.points[:, 0], self.points[:, 1])
        self.points[:, 2] = amplitude * np.cos(np.pi * frequency * radius)
