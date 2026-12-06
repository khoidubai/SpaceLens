"""Camera-space adapter contract. No device/framework imports required."""
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np


@dataclass
class Prediction:
    points: np.ndarray
    depth: np.ndarray
    mask: np.ndarray
    intrinsics: np.ndarray
    normals: np.ndarray | None = None
    units: str = "meter"
    scale_source: str = "learned_metric_prior_uncalibrated"
    metadata: dict = field(default_factory=dict)

    def validate(self):
        shape = self.depth.shape
        if len(shape) != 2 or min(shape) < 2:
            raise ValueError("Depth must be an HxW array, both dimensions >= 2")
        if self.points.shape != (*shape, 3) or self.mask.shape != shape:
            raise ValueError("Point/depth/mask shapes disagree")
        if self.intrinsics.shape != (3, 3) or not np.isfinite(self.intrinsics).all():
            raise ValueError("Invalid normalized intrinsics")
        if min(self.intrinsics[0, 0], self.intrinsics[1, 1]) <= 0:
            raise ValueError("Focal lengths must be positive")
        if not np.allclose(self.intrinsics[2], [0, 0, 1]):
            raise ValueError("Invalid pinhole intrinsics bottom row")
        valid = (self.mask.astype(bool) & np.isfinite(self.depth) & (self.depth > 0)
                 & np.isfinite(self.points).all(axis=-1))
        if not valid.any():
            raise ValueError("Prediction contains no valid geometry")
        if not np.allclose(self.points[..., 2][valid], self.depth[valid], rtol=1e-4, atol=1e-5):
            raise ValueError("Depth must be camera Z, not distance along ray")
        if self.units != "meter":
            raise ValueError("This pipeline requires an explicit meter-scale adapter")
        return valid


class ModelAdapter(Protocol):
    def predict(self, image_rgb: np.ndarray, resolution_level: int) -> Prediction: ...
