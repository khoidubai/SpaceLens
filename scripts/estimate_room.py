"""Experimental partial room candidates from an already executed baseline."""
import argparse
import json
from pathlib import Path
import sys
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reconstruction", required=True, type=Path)
    parser.add_argument("--output", type=Path, help="Defaults to room.json in the reconstruction")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--assume-upright", action="store_true", help="Explicit unverified up=(0,-1,0) assumption")
    group.add_argument("--up", nargs=3, type=float, help="Externally supplied camera-frame up; record provenance separately")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--threshold-m", type=float, default=0.03)
    args = parser.parse_args()
    import numpy as np
    from jsonschema import Draft202012Validator
    from ml.reconstruction.room import estimate_room
    from ml.reconstruction.pipeline import hash_file, write_json

    output = args.output or args.reconstruction / "room.json"
    if output.exists():
        parser.error("Refusing to overwrite existing room output; choose another file")
    points = np.load(args.reconstruction / "pointmap.npy", allow_pickle=False)
    mask = np.load(args.reconstruction / "geometry_mask.npy", allow_pickle=False)
    up = [0, -1, 0] if args.assume_upright else args.up
    start = time.perf_counter()
    result = estimate_room(points[mask], seed=args.seed, up=up,
                           up_source="unverified_camera_upright_assumption" if args.assume_upright else "externally_supplied" if up is not None else None,
                           threshold_m=args.threshold_m)
    result["estimation"]["processing_seconds"] = time.perf_counter() - start
    result["source"] = {"pointmap_sha256": hash_file(args.reconstruction / "pointmap.npy"),
                        "geometry_mask_sha256": hash_file(args.reconstruction / "geometry_mask.npy"),
                        "schema": "packages/contracts/room.schema.json"}
    result["source"]["estimator_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    result["source"]["estimator_dirty"] = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT))
    schema = json.loads((ROOT / "packages/contracts/room.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(result)
    write_json(output, result)
    print(json.dumps({"status": result["estimation"]["status"],
                      "surface_candidate_counts": {key: len(value) for key, value in result["surfaces"].items()},
                      "dimensions": result["estimated_room_dimensions_m"],
                      "processing_seconds": result["estimation"]["processing_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
