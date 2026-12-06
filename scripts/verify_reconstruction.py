"""Validate saved baseline geometry and optionally compare a repeated run."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reconstruction", required=True, type=Path)
    parser.add_argument("--repeat", type=Path)
    args = parser.parse_args()
    import numpy as np
    from PIL import Image
    import trimesh
    from jsonschema import Draft202012Validator
    from ml.reconstruction.pipeline import write_json

    root = args.reconstruction
    metadata = json.loads((root / "reconstruction_metadata.json").read_text())
    metrics = json.loads((root / "metrics.json").read_text())
    camera = json.loads((root / "camera.json").read_text())
    rgb = np.array(Image.open(root / "input_rgb.png"))
    if hashlib.sha256(rgb.tobytes()).hexdigest() != metadata["input_rgb_sha256"]:
        raise ValueError("Canonical inference input hash mismatch")
    points = np.load(root / "pointmap.npy", allow_pickle=False)
    valid = np.load(root / "validity_mask.npy", allow_pickle=False)
    geometry_valid = np.load(root / "geometry_mask.npy", allow_pickle=False)
    cloud = trimesh.load(root / "pointcloud.ply")
    mesh = trimesh.load(root / "scene.glb", force="mesh")
    if not np.isfinite(mesh.vertices).all() or not np.allclose(cloud.vertices, points[geometry_valid]):
        raise ValueError("Exported geometry is invalid or scale/coordinates changed")
    if len(cloud.vertices) != metrics["geometry"]["valid_points"] or len(mesh.faces) != metrics["geometry"]["mesh_triangles"]:
        raise ValueError("Exported geometry counts differ from recorded metrics")
    projected = points[valid] @ np.array(camera["intrinsics_pixels"]).T
    pixels = projected[:, :2] / projected[:, 2, None]
    yy, xx = np.where(valid)
    error = float(np.max(np.abs(pixels - np.column_stack([xx, yy]))))
    if error > .01:
        raise ValueError("Pointmap/intrinsics coordinate mismatch exceeds 0.01 pixels")
    comparisons = {}
    if args.repeat:
        for name in ("depth.npy", "pointmap.npy", "validity_mask.npy", "geometry_mask.npy", "normals.npy"):
            if not (root / name).exists():
                continue
            a = np.load(root / name, allow_pickle=False)
            b = np.load(args.repeat / name, allow_pickle=False)
            equal = bool(np.array_equal(a, b, equal_nan=True))
            delta = 0.0 if a.dtype == bool else float(np.nanmax(np.abs(a-b)))
            comparisons[name] = {"equal": equal, "max_abs_difference": delta}
            if not equal:
                raise ValueError("Repeat differs; inspect environment/determinism before claiming reproducibility")
    room_validated = False
    if (root / "room.json").exists():
        schema = json.loads((ROOT / "packages/contracts/room.schema.json").read_text())
        Draft202012Validator(schema).validate(json.loads((root / "room.json").read_text()))
        room_validated = True
    result = {"schema_version": "1.0.0", "status": "pass", "code_commit": metadata["source_commit"],
              "reconstruction_source_clean": not metadata["source_dirty"],
              "repeat_comparison": comparisons, "projection_max_abs_error_pixels": error,
              "loaded_ply_points": len(cloud.vertices), "loaded_glb_vertices": len(mesh.vertices),
              "loaded_glb_faces": len(mesh.faces), "glb_has_finite_vertices": True,
              "gltf_bounds_m": mesh.bounds.tolist(), "room_schema_validated": room_validated,
              "scope": "same_GPU_same_software_repeat_only_not_cross_hardware_or_metric_accuracy"}
    write_json(root / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
