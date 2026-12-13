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
    parser.add_argument("--data-root", type=Path, help="Reuse an existing checkout's local runtimes/data; source/static assets remain in this checkout")
    args = parser.parse_args()
    import uvicorn
    print(f"SpaceLens Visual Demo: http://127.0.0.1:{args.port}", flush=True)
    if args.data_root:
        from services.api.visual_demo.app import create_app
        uvicorn.run(create_app(args.data_root.resolve()), host="127.0.0.1", port=args.port,
                    workers=1, access_log=True)
    else:
        uvicorn.run("services.api.visual_demo.app:create_app", factory=True,
                    host="127.0.0.1", port=args.port, workers=1, access_log=True)


if __name__ == "__main__":
    main()
