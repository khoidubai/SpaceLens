"""Start the single-worker, loopback-only SpaceLens FastAPI visual demo."""
import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    import uvicorn
    print(f"SpaceLens Visual Demo: http://127.0.0.1:{args.port}", flush=True)
    uvicorn.run("services.api.visual_demo.app:create_app", factory=True,
                host="127.0.0.1", port=args.port, workers=1, access_log=True)


if __name__ == "__main__":
    main()
