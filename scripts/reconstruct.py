"""Run the SpaceLens Phase 1 baseline; use .venv-moge2's interpreter."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/moge2.json")
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--moge-source", type=Path, default=ROOT / ".cache/vendor/MoGe")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--max-side", type=int)
    parser.add_argument("--resolution-level", type=int, choices=range(10))
    parser.add_argument("--mesh-stride", type=int)
    parser.add_argument("--target-faces", type=int)
    args = parser.parse_args()
    from ml.reconstruction.geometry import GeometryConfig
    from ml.reconstruction.pipeline import reconstruct
    from ml.reconstruction.moge2 import ReconstructionOOM

    config = json.loads(args.config.read_text(encoding="utf-8"))
    if args.max_side is not None:
        config["max_image_side"] = args.max_side
    if args.resolution_level is not None:
        config["resolution_level"] = args.resolution_level
    geometry = GeometryConfig(stride=args.mesh_stride if args.mesh_stride is not None else config["mesh_stride"],
                              relative_depth_jump=config["relative_depth_jump"],
                              absolute_depth_jump_m=config["absolute_depth_jump_m"],
                              outlier_mad_multiplier=config["outlier_mad_multiplier"],
                              target_faces=args.target_faces)
    try:
        metrics = reconstruct(args.input, args.checkpoint or ROOT / config["checkpoint_local"],
                              args.moge_source, args.output, config, args.device, geometry)
    except (OSError, ValueError, RuntimeError, ReconstructionOOM) as error:
        print(f"FAIL: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    print(json.dumps(metrics, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
