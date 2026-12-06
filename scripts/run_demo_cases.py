"""Run selected genuine local cases through the live API, preserving every job."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import time
import urllib.request
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    parser.add_argument("--cases", nargs="+", required=True)
    parser.add_argument("--modes", nargs="+", choices=["quick", "multi"], default=["quick", "multi"])
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    if args.report.exists():
        raise FileExistsError("Use a fresh experiment report path")

    def request(path, payload=None, content_type="application/json"):
        headers = {"Origin": args.url, "Content-Type": content_type}
        with urllib.request.urlopen(urllib.request.Request(args.url + path, data=payload, headers=headers), timeout=60) as response:
            return response.read()

    cases = {case["id"]: case for case in json.loads(request("/api/cases"))}
    rows = []
    args.report.parent.mkdir(parents=True, exist_ok=True)
    for case_id in args.cases:
        case = cases[case_id]
        for mode in args.modes:
            if mode == "multi" and len(case["input_ids"]) < 2:
                continue
            ids = case["input_ids"][:1] if mode == "quick" else case["input_ids"]
            payload = {"mode": mode, "input_ids": ids, "case_id": case_id, "same_scene": case["same_scene"]}
            while json.loads(request("/api/health"))["busy"]:
                time.sleep(.5)
            job = json.loads(request("/api/jobs", json.dumps(payload).encode()))
            print("Started", case_id, mode, job["id"], flush=True)
            started = time.monotonic()
            while True:
                status = json.loads(request("/api/jobs/" + job["id"]))
                if status["status"] in {"completed", "failed"}:
                    break
                if time.monotonic() - started > 660:
                    raise TimeoutError("Worker did not reach terminal state")
                time.sleep(.7)
            row = {"case_id": case_id, "mode": mode, "job": status, "ground_truth_evaluated": False}
            if status["status"] == "completed":
                result = json.loads(request("/api/runs/" + job["id"]))
                for key, magic in [("full_mesh", b"glTF"), ("simplified_mesh", b"glTF"), ("pointcloud", b"ply"), ("depth_preview", b"\x89PNG"), ("depth", b"\x93NUMPY")]:
                    if not request(result["files"][key]).startswith(magic):
                        raise ValueError("Invalid artifact " + key)
                if mode == "multi":
                    poses = json.loads(request(result["files"]["camera_poses"]))
                    if len(poses["cameras"]) != len(ids):
                        raise ValueError("Camera count mismatch")
                    for view in result["views"]:
                        if not request(view["depth"]).startswith(b"\x89PNG"):
                            raise ValueError("Missing per-view depth")
                if any(value is not None for value in result["room"]["estimated_room_dimensions_m"].values()):
                    raise ValueError("Uncalibrated experiment must retain unknown room dimensions")
                export = request(result["files"]["export"])
                with zipfile.ZipFile(io.BytesIO(export)) as archive:
                    if archive.testzip():
                        raise ValueError("ZIP CRC failed")
                    for item in json.loads(archive.read("SHA256.json")):
                        if hashlib.sha256(archive.read(item["file"])).hexdigest() != item["sha256"]:
                            raise ValueError("ZIP SHA-256 failed")
                row.update(result=result, export_bytes=len(export), export_sha256=hashlib.sha256(export).hexdigest(), exports_verified=True)
            rows.append(row)
            args.report.write_text(json.dumps({"schema_version": 1, "rows": rows}, indent=2) + "\n", encoding="utf-8")
            print("Finished", mode, status["status"], status.get("error"), flush=True)
    if any(row["job"]["status"] != "completed" for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
