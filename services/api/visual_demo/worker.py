"""One isolated real MoGe-2 or MapAnything GPU job with geometry, room and exports."""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import zipfile

from .storage import FILES, Store, read_json, write_json

ROOT = Path(__file__).resolve().parents[3]


def execute(root, job_id):
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    store = Store(root)
    job = store.job(job_id)
    image = store.input(job["input_id"])
    directory = store.job_dir(job_id)
    start = time.perf_counter()
    store.update(job_id, status="running", stage="Running MoGe-2 on GPU")
    import numpy as np
    from PIL import Image
    from jsonschema import Draft202012Validator
    from ml.reconstruction.pipeline import reconstruct, hash_file
    from ml.reconstruction.geometry import CV_TO_GLTF, GeometryConfig, mesh_from_grid
    from ml.reconstruction.room import estimate_room

    config = read_json(root / "configs/moge2.json")
    full = directory / "full"
    metrics = reconstruct(image["path"], root / config["checkpoint_local"],
                          root / ".cache/vendor/MoGe", full, config)
    store.update(job_id, stage="Creating simplified mesh")
    t = time.perf_counter()
    points = np.load(full / "pointmap.npy", allow_pickle=False)
    depth = np.load(full / "depth.npy", allow_pickle=False)
    valid = np.load(full / "geometry_mask.npy", allow_pickle=False)
    rgb = np.array(Image.open(full / "input_rgb.png"))
    geometry_config = GeometryConfig(stride=config["mesh_stride"],
                                    relative_depth_jump=config["relative_depth_jump"],
                                    absolute_depth_jump_m=config["absolute_depth_jump_m"],
                                    outlier_mad_multiplier=config["outlier_mad_multiplier"], target_faces=20000)
    mesh = mesh_from_grid(points, depth, valid, rgb, geometry_config)
    mesh.apply_transform(CV_TO_GLTF)
    simplified = directory / "simplified"
    simplified.mkdir()
    mesh.export(simplified / "scene.glb", file_type="glb")
    lod_seconds = time.perf_counter() - t
    lod = {"mesh_vertices": len(mesh.vertices), "mesh_triangles": len(mesh.faces),
           "glb_bytes": (simplified / "scene.glb").stat().st_size,
           "valid_points": metrics["geometry"]["valid_points"],
           "pointcloud_bytes": metrics["geometry"]["pointcloud_bytes"]}
    store.update(job_id, stage="Estimating partial room planes")
    t = time.perf_counter()
    up = [0, -1, 0] if job["assume_upright"] else None
    room = estimate_room(points[valid], up=up, seed=config["seed"],
                         up_source="unverified_camera_upright_assumption" if up else None)
    room_seconds = time.perf_counter() - t
    room["source"] = {"pointmap_sha256": hash_file(full / "pointmap.npy"),
                      "geometry_mask_sha256": hash_file(full / "geometry_mask.npy"),
                      "schema": "packages/contracts/room.schema.json",
                      "estimator_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
                      "estimator_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=root))}
    room["estimation"]["processing_seconds"] = room_seconds
    Draft202012Validator(read_json(root / "packages/contracts/room.schema.json")).validate(room)
    write_json(full / "room.json", room)
    store.update(job_id, stage="Preparing verified result export")
    metadata = read_json(full / "reconstruction_metadata.json")
    metadata["visual_demo_environment_lock_sha256"] = hash_file(root / "environments/windows/visual-demo/requirements.lock")
    write_json(full / "reconstruction_metadata.json", metadata)
    t = time.perf_counter()
    index = []
    with zipfile.ZipFile(directory / "results.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for folder in [full, simplified]:
            for path in sorted(folder.iterdir()):
                name = path.relative_to(directory).as_posix()
                archive.write(path, name)
                index.append({"file": name, "sha256": hash_file(path), "size_bytes": path.stat().st_size})
        archive.writestr("SHA256.json", json.dumps(index, indent=2) + "\n")
    with zipfile.ZipFile(directory / "results.zip") as archive:
        if archive.testzip():
            raise ValueError("Export archive CRC check failed")
    export_seconds = time.perf_counter() - t
    demo = {"schema_version": "1.0.0", "total_processing_seconds": time.perf_counter() - start,
            "total_processing_scope": "Worker startup imports, real full pipeline, LOD, partial room estimation and ZIP preparation; excludes queue/upload and final report writing",
            "simplification_seconds": lod_seconds, "room_estimation_seconds": room_seconds,
            "export_preparation_seconds": export_seconds, "simplified_geometry": lod,
            "geometry_configuration": asdict(geometry_config), "pipeline_metrics": "full/metrics.json"}
    write_json(directory / "demo_metrics.json", demo)
    with zipfile.ZipFile(directory / "results.zip", "a", zipfile.ZIP_DEFLATED) as archive:
        archive.write(directory / "demo_metrics.json", "demo_metrics.json")
    store.update(job_id, status="completed", stage="Completed", error=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job-id", required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    try:
        job = Store(ROOT).job(args.job_id)
        from services.api.lab.common import gpu_lease
        with gpu_lease(ROOT):
            if job.get("mode") == "multi":
                execute_multi(ROOT, args.job_id)
            else:
                execute(ROOT, args.job_id)
    except Exception as error:
        traceback.print_exc()
        failure = {"status": "failed", "type": type(error).__name__, "message": str(error),
                   "elapsed_seconds_until_failure": time.perf_counter() - started,
                   "gpu_peak_allocated_bytes": None, "gpu_peak_reserved_bytes": None}
        torch = sys.modules.get("torch")
        if torch is not None and torch.cuda.is_initialized():
            failure.update(gpu_peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                           gpu_peak_reserved_bytes=torch.cuda.max_memory_reserved())
        write_json(Store(ROOT).job_dir(args.job_id) / "failure_metrics.json", failure)
        Store(ROOT).update(args.job_id, status="failed", stage="Failed",
                           error=f"{type(error).__name__}: {error}")
        return 1
    return 0


def execute_multi(root, job_id):
    from scripts.reconstruct_multiview import reconstruct
    store = Store(root)
    job = store.job(job_id)
    directory = store.job_dir(job_id)
    images = [store.input(value)["path"] for value in job["input_ids"]]
    store.update(job_id, status="running", stage="Running MapAnything multi-view on GPU")
    start = time.perf_counter()
    metrics = reconstruct(images, directory / "full", assume_upright=job["assume_upright"])
    store.update(job_id, stage="Preparing multi-view export")
    (directory / "simplified").mkdir()
    import shutil
    shutil.copyfile(directory / "full/scene_simplified.glb", directory / "simplified/scene.glb")
    from ml.reconstruction.pipeline import hash_file
    index = []
    with zipfile.ZipFile(directory / "results.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for path in sorted((directory / "full").rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(directory).as_posix())
                index.append({"file": path.relative_to(directory).as_posix(), "sha256": hash_file(path), "size_bytes": path.stat().st_size})
        archive.write(directory / "simplified/scene.glb", "simplified/scene.glb")
        index.append({"file": "simplified/scene.glb", "sha256": hash_file(directory / "simplified/scene.glb")})
        archive.writestr("SHA256.json", json.dumps(index, indent=2) + "\n")
    write_json(directory / "demo_metrics.json", {"schema_version": "1.0.0",
               "total_processing_seconds": time.perf_counter() - start,
               "total_processing_scope": "Real MapAnything, per-view geometry, pose exports, partial room and ZIP; excludes upload/queue",
               "simplified_geometry": metrics["simplified_geometry"], "pipeline_metrics": "full/metrics.json"})
    with zipfile.ZipFile(directory / "results.zip", "a", zipfile.ZIP_DEFLATED) as archive:
        archive.write(directory / "demo_metrics.json", "demo_metrics.json")
        if archive.testzip():
            raise ValueError("Multi-view ZIP failed CRC")
    store.update(job_id, status="completed", stage="Completed", error=None)


if __name__ == "__main__":
    raise SystemExit(main())
