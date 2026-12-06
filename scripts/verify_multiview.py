"""Validate actual multi-view export consistency; this is not accuracy evaluation."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def verify(directory):
    from jsonschema import Draft202012Validator
    directory = Path(directory)
    poses = json.loads((directory / "camera_poses.json").read_text())
    metrics = json.loads((directory / "metrics.json").read_text())
    room = json.loads((directory / "room.json").read_text())
    Draft202012Validator(json.loads((ROOT / "packages/contracts/room.schema.json").read_text())).validate(room)
    points = np.load(directory / "fused_points.npy")
    cloud = trimesh.load(directory / "pointcloud.ply", process=False)
    if len(points) != metrics["geometry"]["valid_points"] or not np.allclose(points, cloud.vertices, atol=1e-5):
        raise ValueError("Point cloud export changed geometry/count")
    transformed, residuals = [], []
    for camera in poses["cameras"]:
        view = directory / "views" / f"{camera['view']:02d}"
        pointmap = np.load(view / "pointmap.npy")
        valid = np.load(view / "geometry_mask.npy")
        depth = np.load(view / "depth.npy")
        if not np.allclose(pointmap[..., 2][valid], depth[valid], atol=1e-4):
            raise ValueError("Camera Z depth mismatch")
        transform = np.asarray(camera["camera_to_world"])
        if not np.allclose(transform[:3, :3].T @ transform[:3, :3], np.eye(3), atol=2e-4) or not np.isclose(np.linalg.det(transform[:3, :3]), 1, atol=2e-4):
            raise ValueError("Pose is not a rigid proper rotation")
        if camera["view"] == 0 and not np.allclose(transform, np.eye(4), atol=2e-4):
            raise ValueError("First camera frame gauge mismatch")
        transformed.append(pointmap[valid] @ transform[:3, :3].T + transform[:3, 3])
        intrinsic = np.asarray(camera["intrinsics_pixels"])
        h, w = valid.shape
        record = json.loads((view / "camera.json").read_text())
        if not np.allclose(record["intrinsics_pixels"], intrinsic, atol=1e-4):
            raise ValueError("Half-pixel intrinsics conversion mismatch")
        y, x = np.indices((h, w))
        projected = pointmap[valid] @ intrinsic.T
        projected = projected[:, :2] / projected[:, 2:3]
        error = np.linalg.norm(projected - np.stack([x[valid], y[valid]], axis=1), axis=1)
        residuals.append({"view": camera["view"], "median_px": float(np.median(error)), "p95_px": float(np.percentile(error, 95)),
                          "interpretation": "Model point rays vs estimated pinhole intrinsics; self-consistency, not ground-truth accuracy"})
    if not np.allclose(np.concatenate(transformed), points, atol=1e-4):
        raise ValueError("Camera pose transform differs from fused export")
    meshes = {}
    for name, expected in [("scene.glb", metrics["geometry"]), ("scene_simplified.glb", metrics["simplified_geometry"])]:
        mesh = trimesh.load(directory / name, force="mesh", process=False)
        if len(mesh.faces) != expected["mesh_triangles"] or not np.isfinite(mesh.vertices).all():
            raise ValueError("Invalid GLB export/count")
        meshes[name] = {"vertices": len(mesh.vertices), "triangles": len(mesh.faces), "size_bytes": (directory / name).stat().st_size}
    return {"status": "pass", "point_count": len(points), "camera_count": len(poses["cameras"]),
            "meshes": meshes, "pinhole_self_consistency": residuals, "room_dimensions": room["estimated_room_dimensions_m"],
            "output_directory_bytes": sum(path.stat().st_size for path in directory.rglob("*") if path.is_file()),
            "ground_truth_evaluated": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.directory), indent=2))
