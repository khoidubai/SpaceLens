"""Upload genuine official paired photos, save a case and run both real models."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        raise FileExistsError("Use a fresh report path")

    def post(path, data, content_type="application/json"):
        req = urllib.request.Request(args.url + path, data=data, headers={"Origin": args.url, "Content-Type": content_type})
        with urllib.request.urlopen(req, timeout=60) as response:
            return json.load(response)

    ids = []
    for index in range(2):
        path = ROOT / f"data/test-cases/official-desk/inputs/view-{index:02d}.jpg"
        original = path.read_bytes()
        boundary = uuid.uuid4().hex
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()
                + original + f"\r\n--{boundary}--\r\n".encode())
        image = post("/api/uploads", body, "multipart/form-data; boundary=" + boundary)
        with urllib.request.urlopen(args.url + image["url"], timeout=60) as response:
            if response.read() != original:
                raise ValueError("Upload changed original RGB bytes")
        ids.append(image["id"])
    case = post("/api/cases", json.dumps({"name": "Official Desk upload E2E", "input_ids": ids, "same_scene": True}).encode())
    print("Created real upload case", case["id"], flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts/run_demo_cases.py"), "--url", args.url,
                    "--cases", case["id"], "--modes", "quick", "multi", "--report", str(args.report)], check=True)


if __name__ == "__main__":
    main()
