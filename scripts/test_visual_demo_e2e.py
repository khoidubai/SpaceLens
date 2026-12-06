"""Exercise the live loopback app with a real photo and real CUDA inference."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import time
import urllib.error
import urllib.request
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    parser.add_argument("--image", type=Path, default=ROOT / "data/samples/01_HouseIndoor.jpg")
    args = parser.parse_args()
    base = args.url.rstrip("/")

    def get(path):
        with urllib.request.urlopen(base + path, timeout=60) as response:
            return response.read()

    def post(path, payload, content_type="application/json"):
        request = urllib.request.Request(base + path, data=payload, method="POST",
                                         headers={"Content-Type": content_type, "Origin": base})
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)

    health = json.loads(get("/api/health"))
    if not health["cuda_available"] or not health["checkpoint_available"]:
        raise RuntimeError("Real CUDA/checkpoint required for this E2E, no fallback data")
    boundary = "SpaceLens" + uuid.uuid4().hex
    photo = args.image.read_bytes()
    multipart = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{args.image.name}\"\r\nContent-Type: image/jpeg\r\n\r\n".encode()
                 + photo + f"\r\n--{boundary}--\r\n".encode())
    image = post("/api/uploads", multipart, "multipart/form-data; boundary=" + boundary)
    if get(image["url"]) != photo:
        raise ValueError("Original RGB upload was changed")
    job = post("/api/jobs", json.dumps({"input_id": image["id"], "assume_upright": False}).encode())
    try:
        post("/api/jobs", json.dumps({"input_id": image["id"]}).encode())
        raise ValueError("Concurrent GPU job was not rejected")
    except urllib.error.HTTPError as response:
        if response.code != 409:
            raise
    started = time.perf_counter()
    while True:
        status = json.loads(get("/api/jobs/" + job["id"]))
        if status["status"] == "failed":
            raise RuntimeError(status["error"])
        if status["status"] == "completed":
            break
        if time.perf_counter() - started > 180:
            raise TimeoutError("GPU E2E timed out")
        time.sleep(.5)
    result = json.loads(get("/api/runs/" + job["id"]))
    for key, magic in [("full_mesh", b"glTF"), ("simplified_mesh", b"glTF"), ("pointcloud", b"ply"), ("depth_preview", b"\x89PNG"), ("depth", b"\x93NUMPY")]:
        if not get(result["files"][key]).startswith(magic):
            raise ValueError("Invalid actual artifact: " + key)
    if result["metrics"]["geometry"]["valid_points"] <= 0 or result["metrics"]["timings_seconds"]["inference"] <= 0:
        raise ValueError("Missing measured reconstruction data")
    if any(value is not None for value in result["room"]["estimated_room_dimensions_m"].values()):
        raise ValueError("Uncalibrated single-view demo must not invent dimensions")
    export = get(result["files"]["export"] + "?download=true")
    with zipfile.ZipFile(io.BytesIO(export)) as archive:
        if archive.testzip():
            raise ValueError("Downloaded ZIP failed CRC")
        for record in json.loads(archive.read("SHA256.json")):
            if hashlib.sha256(archive.read(record["file"])).hexdigest() != record["sha256"]:
                raise ValueError("Downloaded artifact hash mismatch")
    report = {"status": "pass", "url": base, "input_sha256": hashlib.sha256(photo).hexdigest(),
              "job_id": job["id"], "real_cuda_inference": True,
              "inference_seconds": result["metrics"]["timings_seconds"]["inference"],
              "total_processing_seconds": result["total_processing_seconds"],
              "full_geometry": result["metrics"]["geometry"], "simplified_geometry": result["simplified_geometry"],
              "room_status": result["room"]["estimation"]["status"],
              "dimensions": result["room"]["estimated_room_dimensions_m"],
              "original_upload_preserved": True, "actual_export_magic_verified": True,
              "concurrent_gpu_job_rejected_409": True,
              "downloaded_zip_sha256": hashlib.sha256(export).hexdigest(),
              "downloaded_zip_bytes": len(export), "downloaded_zip_file_hashes_verified": True}
    report_path = ROOT / ".cache/visual-demo/e2e-api.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
