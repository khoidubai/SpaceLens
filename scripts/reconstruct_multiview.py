"""Execute real MapAnything multi-view reconstruction using its isolated interpreter."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")


def reconstruct(images, output, long_edge=None, assume_upright=False):
    import numpy as np
    from PIL import Image
    import torch
    import trimesh
    from jsonschema import Draft202012Validator
    from ml.reconstruction.mapanything import MapAnythingAdapter
    from ml.reconstruction.contracts import Prediction
    from ml.reconstruction.geometry import CV_TO_GLTF, GeometryConfig, clean_mask, mesh_from_grid
    from ml.reconstruction.pipeline import hash_file, write_json, save_prediction, camera_record
    from ml.reconstruction.room import estimate_room

    config = json.loads((ROOT / "configs/mapanything.json").read_text())
    output = Path(output)
    if len(images) < 2 or len(images) > config["max_views"]:
        raise ValueError(f"MapAnything profile requires 2-{config['max_views']} views from the same scene")
    hashes = [hash_file(path) for path in images]
    if len(set(hashes)) != len(images):
        raise ValueError("Duplicate images are not independent multi-view observations")
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Use a fresh output directory")
    output.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    started = datetime.now(timezone.utc).isoformat()
    checkpoint = ROOT / config["checkpoint_local"] / "model.safetensors"
    if hash_file(checkpoint) != config["checkpoint_sha256"]:
        raise ValueError("MapAnything official checkpoint SHA-256 mismatch")
    torch.manual_seed(config["seed"])
    np.random.seed(config["seed"])
    torch.cuda.reset_peak_memory_stats()
    adapter = MapAnythingAdapter(ROOT, config)
    raw, measurement = adapter.predict(images, long_edge)
    t = time.perf_counter()
    poses_original = [item["camera_poses"] for item in raw]
    world_to_first = np.linalg.inv(poses_original[0])
    clouds, colors, meshes, lod_meshes, cameras, cleaned_masks = [], [], [], [], [], []
    geometry = GeometryConfig(stride=config["mesh_stride"])
    for index, (path, pred) in enumerate(zip(images, raw)):
        viewdir = output / "views" / f"{index:02d}"
        viewdir.mkdir(parents=True)
        rgb = np.clip(pred["img_no_norm"] * (255 if pred["img_no_norm"].max() <= 1.01 else 1), 0, 255).astype(np.uint8)
        depth = pred["depth_z"].squeeze(-1)
        h, w = depth.shape
        intrinsics = pred["intrinsics"].copy()
        normalized = intrinsics.copy()
        normalized[0] /= w
        normalized[1] /= h
        normalized[0, 2] += .5 / w
        normalized[1, 2] += .5 / h
        prediction = Prediction(pred["pts3d_cam"], depth, pred["mask"].squeeze(-1).astype(bool), normalized,
                                metadata={"adapter": "mapanything", "view": index})
        valid = clean_mask(prediction)
        cleaned_masks.append(valid)
        save_prediction(prediction, viewdir)
        np.save(viewdir / "geometry_mask.npy", valid)
        Image.fromarray(rgb).save(viewdir / "input_rgb.png")
        shutil.copyfile(path, viewdir / ("input_original" + path.suffix.lower()))
        transform = world_to_first @ poses_original[index]
        points = prediction.points[valid] @ transform[:3, :3].T + transform[:3, 3]
        clouds.append(points)
        colors.append(rgb[valid])
        mesh = mesh_from_grid(prediction.points, depth, valid, rgb, geometry)
        mesh.apply_transform(transform)
        meshes.append(mesh)
        lod_config = GeometryConfig(stride=config["mesh_stride"], target_faces=max(4, 20000 // len(images)))
        lod = mesh_from_grid(prediction.points, depth, valid, rgb, lod_config)
        lod.apply_transform(transform)
        lod_meshes.append(lod)
        camera = camera_record(prediction, {"width": w, "height": h})
        camera["extrinsics"] = {"camera_to_local": transform.tolist(), "note": "Model-estimated pose, first-view camera gauge"}
        write_json(viewdir / "camera.json", camera)
        cameras.append({"view": index, "original_name": path.name, "camera_to_world": transform.tolist(),
                        "original_model_camera_to_world": poses_original[index].tolist(),
                        "intrinsics_pixels": intrinsics.tolist(), "width": w, "height": h})
    all_points, all_colors = np.concatenate(clouds), np.concatenate(colors)
    trimesh.points.PointCloud(all_points, colors=all_colors).export(output / "pointcloud.ply")
    mesh = trimesh.util.concatenate(meshes)
    mesh.apply_transform(CV_TO_GLTF)
    mesh.export(output / "scene.glb")
    lod = trimesh.util.concatenate(lod_meshes)
    lod.apply_transform(CV_TO_GLTF)
    lod.export(output / "scene_simplified.glb")
    np.save(output / "fused_points.npy", all_points.astype(np.float32))
    for name in ["depth.npy", "pointmap.npy", "geometry_mask.npy", "validity_mask.npy", "input_rgb.png", "depth_preview.png", "camera.json"]:
        shutil.copyfile(output / "views/00" / name, output / name)
    shutil.copyfile(images[0], output / ("input_original" + images[0].suffix.lower()))
    Image.open(output / "input_rgb.png").save(output / "input.jpg", quality=95)
    write_json(output / "camera_poses.json", {"schema_version": "1.0.0", "units": "meter",
               "frame": "opencv_first_camera_right_handed", "world_to_first_camera": world_to_first.tolist(),
               "scale": "learned_metric_prior_uncalibrated", "cameras": cameras})
    room = estimate_room(all_points, up=[0, -1, 0] if assume_upright else None,
                         up_source="unverified_first_camera_upright_assumption" if assume_upright else None)
    room["source"] = {"adapter": "mapanything", "views": len(images), "geometry": "fused_points.npy",
                      "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()}
    room["limitations"].append("Multi-view support does not establish complete room coverage or correct plane semantics")
    Draft202012Validator(json.loads((ROOT / "packages/contracts/room.schema.json").read_text())).validate(room)
    write_json(output / "room.json", room)
    voxel_count = len(np.unique(np.floor(all_points / .02).astype(np.int64), axis=0))
    geo_seconds = time.perf_counter() - t
    full_geometry = {"valid_points": len(all_points), "mesh_vertices": len(mesh.vertices), "mesh_triangles": len(mesh.faces),
                     "glb_bytes": (output / "scene.glb").stat().st_size,
                     "pointcloud_bytes": (output / "pointcloud.ply").stat().st_size}
    simplified = {**full_geometry, "mesh_vertices": len(lod.vertices), "mesh_triangles": len(lod.faces),
                  "glb_bytes": (output / "scene_simplified.glb").stat().st_size}
    metrics = {"schema_version": "1.0.0", "adapter": "mapanything", "view_count": len(images), "started_utc": started,
               "timings_seconds": {"model_loading": adapter.load_seconds, "preprocessing": measurement["preprocessing_seconds"], "inference": measurement["inference_seconds"],
                                   "geometry_and_exports": geo_seconds, "total_reconstruction": time.perf_counter() - start},
               "timing_scope": "Inference includes official infer postprocessing and CPU output transfer; total includes checkpoint SHA verification and room/export generation",
               "gpu_peak_allocated_bytes": torch.cuda.max_memory_allocated(),
               "gpu_peak_reserved_bytes": torch.cuda.max_memory_reserved(), "geometry": full_geometry,
               "simplified_geometry": simplified, "checkpoint_bytes": checkpoint.stat().st_size,
               "coverage_proxies": {"union_voxels_at_2cm_predicted_scale": voxel_count,
                                    "valid_pixels_per_view": [int(mask.sum()) for mask in cleaned_masks],
                                    "note": "Predicted-scale support proxies, not ground-truth room coverage"},
               "accuracy": {"ground_truth_available": False, "metric_error": None},
               "hardware": {"gpu": torch.cuda.get_device_name(), "torch_cuda_runtime": torch.version.cuda},
               "software": {name: importlib.metadata.version(name) for name in ["torch", "torchvision", "uniception", "numpy", "safetensors"]}}
    write_json(output / "metrics.json", metrics)
    write_json(output / "reconstruction_metadata.json", {"schema_version": "1.0.0", "adapter": "mapanything",
               "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
               "source_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)),
               "model_configuration": config, "attempts": measurement["attempts"], "inputs": [
                   {"name": path.name, "sha256": value} for path, value in zip(images, hashes)],
               "units": "meter", "scale_source": "learned_metric_prior_uncalibrated",
               "environment_lock_sha256": hash_file(ROOT / "environments/windows/mapanything/requirements.lock"),
               "scope": "observed_multi_view_surface_estimates_not_complete_room",
               "world_gauge_change": "Rigid transform to first predicted camera; original poses preserved; no scale change",
               "mesh_policy": "Per-view continuous surfaces concatenated; no cross-view hole filling or watertight completion"})
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", nargs="+", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--long-edge", type=int)
    parser.add_argument("--assume-upright", action="store_true")
    args = parser.parse_args()
    fresh = not args.output.exists() or not any(args.output.iterdir())
    try:
        print(json.dumps(reconstruct(args.images, args.output, args.long_edge, args.assume_upright), indent=2))
    except Exception as error:
        import traceback
        traceback.print_exc()
        if fresh:
            args.output.mkdir(parents=True, exist_ok=True)
            (args.output / "failure.json").write_text(json.dumps({"status": "failed", "type": type(error).__name__, "message": str(error)}, indent=2) + "\n")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
