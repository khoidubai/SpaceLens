"""Reconstruction orchestration with explicit provenance, timing and units."""
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from .geometry import CV_TO_GLTF, GeometryConfig, export_geometry


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n",
                          encoding="utf-8", newline="\n")


def hash_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_rgb(path, max_side=768):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError("Input image does not exist")
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        raise ValueError("Only JPEG and PNG RGB photographs are supported")
    if max_side < 32:
        raise ValueError("max_side must be >= 32")
    try:
        with Image.open(path) as image:
            if image.format not in {"JPEG", "PNG"}:
                raise ValueError("Image content must be JPEG or PNG")
            image = ImageOps.exif_transpose(image).convert("RGB")
            original_size = image.size
            image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            if min(image.size) < 16:
                raise ValueError("Image is too small or has an extreme aspect ratio")
            if not 0.5 <= image.width / image.height <= 2:
                raise ValueError("MoGe baseline supports aspect ratios from 1:2 to 2:1")
            return np.array(image), {"original_width": original_size[0],
                                     "original_height": original_size[1],
                                     "width": image.width, "height": image.height,
                                     "exif_orientation_applied": True}
    except (UnidentifiedImageError, OSError) as error:
        raise ValueError("Unreadable or corrupt input image") from error


def camera_record(prediction, size):
    height, width = prediction.depth.shape
    normalized = prediction.intrinsics.astype(np.float64)
    # MoGe/utils3d normalized UV uses pixel centers (u+.5)/W, (v+.5)/H.
    pixel = normalized.copy()
    pixel[0, :] *= width
    pixel[1, :] *= height
    pixel[0, 2] -= 0.5
    pixel[1, 2] -= 0.5
    return {"schema_version": "1.0.0", "units": prediction.units,
            "scale_source": prediction.scale_source, "scale_calibrated": False,
            "frame": "opencv_camera_right_handed", "axes": {"x": "right", "y": "down", "z": "forward"},
            "depth_definition": "camera_z_not_euclidean_range",
            "intrinsics_normalized": normalized.tolist(), "intrinsics_pixels": pixel.tolist(),
            "pixel_convention": "zero_based_centers; normalized=(pixel+0.5)/size",
            "image": size, "extrinsics": {"camera_to_local": np.eye(4).tolist(),
                                          "note": "Local camera origin, no world pose estimated"},
            "gltf": {"units": "meter", "axes": {"x": "right", "y": "up", "z": "backward"},
                     "opencv_to_gltf": CV_TO_GLTF.tolist()},
            "unity": {"note": "Unity is left-handed; viewer must explicitly convert handedness/winding. Do not assume glTF importer conventions.",
                      "opencv_to_unity_if_no_importer_transform": np.diag([1., -1., 1., 1.]).tolist()}}


def save_prediction(prediction, output):
    valid = prediction.validate()
    depth = np.where(valid, prediction.depth, np.nan).astype(np.float32)
    points = np.where(valid[..., None], prediction.points, np.nan).astype(np.float32)
    np.save(output / "depth.npy", depth)
    np.save(output / "pointmap.npy", points)
    np.save(output / "validity_mask.npy", valid)
    if prediction.normals is not None:
        np.save(output / "normals.npy", prediction.normals.astype(np.float32))
    lo, hi = np.percentile(depth[valid], [2, 98])
    display = np.zeros((*depth.shape, 3), dtype=np.uint8)
    fraction = np.clip((depth[valid] - lo) / max(float(hi - lo), 1e-8), 0, 1)
    # Preview only: near is bright, far is dark. NPY retains metric values.
    display[valid] = np.repeat(((1 - fraction) * 255).astype(np.uint8)[:, None], 3, axis=1)
    Image.fromarray(display).save(output / "depth_preview.png")
    return {"min_m": float(depth[valid].min()), "max_m": float(depth[valid].max()),
            "median_m": float(np.median(depth[valid])), "valid_fraction": float(valid.mean())}


def software_environment():
    names = ["torch", "torchvision", "numpy", "scipy", "pillow", "trimesh",
             "fast-simplification", "opencv-python-headless", "utils3d"]
    return {"python": platform.python_version(), "os": platform.platform(),
            "architecture": platform.machine(), "packages": {
                name: importlib.metadata.version(name) for name in names}}


def reconstruct(image_path, checkpoint, source, output, config, device="cuda",
                geometry_config=None):
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    from .moge2 import MoGe2Adapter
    import torch

    if geometry_config is not None:
        geometry_config.validate()
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Output directory is not empty; use a unique run ID")
    output.mkdir(parents=True, exist_ok=True)
    started_utc = datetime.now(timezone.utc).isoformat()
    start = time.perf_counter()
    t = time.perf_counter()
    checkpoint_hash = hash_file(checkpoint)
    if config.get("checkpoint_sha256") and checkpoint_hash != config["checkpoint_sha256"]:
        raise ValueError("Checkpoint SHA-256 does not match the configured official weights")
    checkpoint_verification_seconds = time.perf_counter() - t
    t = time.perf_counter()
    rgb, size = load_rgb(image_path, config["max_image_side"])
    source_hash = hash_file(image_path)
    Image.fromarray(rgb).save(output / "input.jpg", quality=95)
    # Lossless canonical pixels make the exact inference input reproducible.
    Image.fromarray(rgb).save(output / "input_rgb.png")
    shutil.copyfile(image_path, output / ("input_original" + Path(image_path).suffix.lower()))
    preprocess_seconds = time.perf_counter() - t
    torch.manual_seed(config["seed"])
    torch.use_deterministic_algorithms(True)
    np.random.seed(config["seed"])
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    if device.startswith("cuda"):
        torch.cuda.reset_peak_memory_stats(torch.device(device))
    adapter = MoGe2Adapter(checkpoint, source, device, config["source_revision"])
    t = time.perf_counter()
    prediction = adapter.predict(rgb, config["resolution_level"])
    adapter.synchronize()
    infer_seconds = time.perf_counter() - t
    t = time.perf_counter()
    depth_summary = save_prediction(prediction, output)
    camera = camera_record(prediction, size)
    write_json(output / "camera.json", camera)
    geometry_config = geometry_config or GeometryConfig(
        stride=config["mesh_stride"], relative_depth_jump=config["relative_depth_jump"],
        absolute_depth_jump_m=config["absolute_depth_jump_m"],
        outlier_mad_multiplier=config["outlier_mad_multiplier"])
    geometry_metrics, _ = export_geometry(prediction, rgb, output, geometry_config)
    geometry_seconds = time.perf_counter() - t
    total_seconds = time.perf_counter() - start
    peak = torch.cuda.max_memory_allocated(adapter.device) if adapter.device.type == "cuda" else None
    reserved = torch.cuda.max_memory_reserved(adapter.device) if adapter.device.type == "cuda" else None
    metrics = {"schema_version": "1.0.0", "status": "measured_single_run",
               "started_utc": started_utc,
               "timings_seconds": {"checkpoint_verification": checkpoint_verification_seconds,
                                   "preprocessing": preprocess_seconds,
                                   "model_loading": adapter.load_seconds,
                                   "inference": infer_seconds,
                                   "geometry_and_exports": geometry_seconds,
                                   "total_reconstruction": total_seconds},
               "gpu_peak_allocated_bytes": peak, "gpu_peak_reserved_bytes": reserved,
               "gpu_memory_scope": "PyTorch allocator for this process, includes model load; excludes desktop/driver allocations",
               "checkpoint_bytes": Path(checkpoint).stat().st_size,
               "geometry": geometry_metrics, "depth": depth_summary,
               "accuracy": {"ground_truth_available": False, "metric_error": None},
               "hardware": {"gpu": torch.cuda.get_device_name(adapter.device) if adapter.device.type == "cuda" else None,
                            "gpu_total_bytes": torch.cuda.get_device_properties(adapter.device).total_memory if adapter.device.type == "cuda" else None,
                            "torch_cuda_runtime": torch.version.cuda},
               "software": software_environment()}
    root = Path(__file__).resolve().parents[2]
    code_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=root))
    metadata = {"schema_version": "1.0.0", "input_source_sha256": source_hash,
                "input_rgb_sha256": hashlib.sha256(rgb.tobytes()).hexdigest(),
                "input_jpg_is_lossy_preview": True, "lossless_inference_input": "input_rgb.png",
                "source_commit": code_commit, "source_dirty": dirty,
                "model_source_revision": config["source_revision"],
                "checkpoint_revision": config["model_revision"],
                "checkpoint_sha256": checkpoint_hash,
                "environment_lock_sha256": hash_file(root / "environments/windows/moge2/requirements.lock"),
                "prediction": prediction.metadata, "configuration": config,
                "geometry_configuration": asdict(geometry_config),
                "scope": "single_view_visible_surface_estimate_not_complete_room",
                "units": prediction.units, "scale_source": prediction.scale_source,
                "original_metric_scale_preserved": True,
                "geometry_completion": "none", "camera": "camera.json"}
    write_json(output / "metrics.json", metrics)
    write_json(output / "reconstruction_metadata.json", metadata)
    return metrics
