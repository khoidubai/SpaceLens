"""Conservative observed-surface meshing. No hole filling or unseen completion."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
import trimesh

from .contracts import Prediction

# OpenCV RH (right/down/forward) -> glTF RH (right/up/backward), meters.
CV_TO_GLTF = np.diag([1.0, -1.0, -1.0, 1.0])


@dataclass
class GeometryConfig:
    stride: int = 2
    relative_depth_jump: float = 0.04
    absolute_depth_jump_m: float = 0.02
    outlier_mad_multiplier: float = 6.0
    target_faces: int | None = None

    def validate(self):
        if self.stride < 1 or self.relative_depth_jump <= 0 or self.absolute_depth_jump_m < 0:
            raise ValueError("Invalid geometry stride/depth threshold")
        if self.outlier_mad_multiplier < 0:
            raise ValueError("Outlier multiplier must be nonnegative")
        if self.target_faces is not None and self.target_faces < 4:
            raise ValueError("target_faces must be >= 4")


def clean_mask(prediction: Prediction, multiplier=6.0):
    valid = prediction.validate().copy()
    if multiplier > 0 and valid.sum() > 16:
        points = prediction.points[valid].astype(np.float64)
        distances, _ = cKDTree(points).query(points, k=9, workers=1)
        means = distances[:, 1:].mean(axis=1)
        median = np.median(means)
        mad = np.median(np.abs(means - median))
        limit = median + multiplier * max(1.4826 * mad, median * 0.05, 1e-8)
        valid[valid] = means <= limit
    if valid.sum() < 3:
        raise ValueError("Too few valid points after filtering")
    return valid


def mesh_from_grid(points, depth, valid, rgb, config):
    config.validate()
    height, width = depth.shape
    rows = np.arange(0, height, config.stride)
    cols = np.arange(0, width, config.stride)
    if min(len(rows), len(cols)) < 2:
        raise ValueError("Mesh stride leaves fewer than two samples per dimension")
    grid = np.arange(len(rows) * len(cols)).reshape(len(rows), len(cols))
    triangles = np.stack([
        np.stack([grid[:-1, :-1], grid[1:, :-1], grid[:-1, 1:]], axis=-1),
        np.stack([grid[:-1, 1:], grid[1:, :-1], grid[1:, 1:]], axis=-1)
    ], axis=2).reshape(-1, 3)
    # Every pixel within each coarse cell must be valid and continuous; checking
    # only its four sampled corners would bridge holes/discontinuities at stride > 1.
    cell_ok = np.ones((len(rows)-1, len(cols)-1), dtype=bool)
    cell_min = np.full(cell_ok.shape, np.inf)
    cell_max = np.full(cell_ok.shape, -np.inf)
    for dy in range(config.stride + 1):
        rr = np.minimum(rows[:-1] + dy, rows[1:])
        for dx in range(config.stride + 1):
            cc = np.minimum(cols[:-1] + dx, cols[1:])
            block_valid = valid[np.ix_(rr, cc)]
            values = depth[np.ix_(rr, cc)]
            cell_ok &= block_valid
            cell_min = np.minimum(cell_min, np.where(block_valid, values, np.inf))
            cell_max = np.maximum(cell_max, np.where(block_valid, values, -np.inf))
    with np.errstate(invalid="ignore"):
        cell_ok &= cell_max - cell_min <= (config.absolute_depth_jump_m
                                         + config.relative_depth_jump * cell_min)
    triangles = triangles[np.repeat(cell_ok.reshape(-1), 2)]
    if not len(triangles):
        raise ValueError("No continuous valid triangles; reduce stride or inspect depth")
    vertices = points[np.ix_(rows, cols)].reshape(-1, 3)
    colors = rgb[np.ix_(rows, cols)].reshape(-1, 3)
    used, inverse = np.unique(triangles, return_inverse=True)
    # Winding faces the source camera in OpenCV coordinates.
    mesh = trimesh.Trimesh(vertices=vertices[used], faces=inverse.reshape(-1, 3),
                           vertex_colors=colors[used], process=False)
    if config.target_faces and len(mesh.faces) > config.target_faces:
        # Edge-collapse decimation preserves mesh connectivity; no Poisson or
        # watertight completion. Vertex colors are transferred by nearest neighbor.
        original = mesh
        mesh = mesh.simplify_quadric_decimation(face_count=config.target_faces)
        _, nearest = cKDTree(original.vertices).query(mesh.vertices)
        mesh.visual.vertex_colors = original.visual.vertex_colors[nearest]
    mesh.remove_unreferenced_vertices()
    return mesh


def export_geometry(prediction, rgb, output, config):
    config.validate()
    output = Path(output)
    valid = clean_mask(prediction, config.outlier_mad_multiplier)
    cloud = trimesh.points.PointCloud(prediction.points[valid], colors=rgb[valid])
    cloud.export(output / "pointcloud.ply", file_type="ply")
    mesh = mesh_from_grid(prediction.points, prediction.depth, valid, rgb, config)
    gltf_mesh = mesh.copy()
    gltf_mesh.apply_transform(CV_TO_GLTF)
    gltf_mesh.export(output / "scene.glb", file_type="glb")
    np.save(output / "geometry_mask.npy", valid)
    return {"valid_points": int(valid.sum()),
            "rejected_points": int(valid.size - valid.sum()),
            "mesh_vertices": int(len(mesh.vertices)), "mesh_triangles": int(len(mesh.faces)),
            "pointcloud_bytes": (output / "pointcloud.ply").stat().st_size,
            "glb_bytes": (output / "scene.glb").stat().st_size}, valid
