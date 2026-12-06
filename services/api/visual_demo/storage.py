"""Small durable local job records and an explicit artifact allowlist."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import uuid

ID = re.compile(r"^[a-f0-9]{32}$")
SAMPLE_ID = "official-houseindoor"
BASELINE_ID = "baseline-houseindoor"
FILES = {
    "rgb": "full/input_original.jpg", "canonical_rgb": "full/input_rgb.png",
    "depth_preview": "full/depth_preview.png", "depth": "full/depth.npy",
    "pointmap": "full/pointmap.npy", "mask": "full/geometry_mask.npy",
    "pointcloud": "full/pointcloud.ply", "full_mesh": "full/scene.glb",
    "simplified_mesh": "simplified/scene.glb", "camera": "full/camera.json",
    "room": "full/room.json", "metrics": "demo_metrics.json",
    "pipeline_metrics": "full/metrics.json", "metadata": "full/reconstruction_metadata.json",
    "export": "results.zip",
}


def now():
    return datetime.now(timezone.utc).isoformat()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n",
                         encoding="utf-8", newline="\n")
    temporary.replace(path)


class Store:
    def __init__(self, root):
        self.root = Path(root)
        self.jobs = self.root / "artifacts/visual-demo/jobs"
        self.uploads = self.root / "data/visual-demo/uploads"
        self.jobs.mkdir(parents=True, exist_ok=True)
        self.uploads.mkdir(parents=True, exist_ok=True)

    def job_dir(self, job_id):
        if not ID.fullmatch(job_id):
            raise ValueError("Invalid job ID")
        return self.jobs / job_id

    def job(self, job_id):
        return read_json(self.job_dir(job_id) / "job.json")

    def update(self, job_id, **values):
        path = self.job_dir(job_id) / "job.json"
        record = read_json(path)
        record.update(values, updated_utc=now())
        write_json(path, record)
        return record

    def input(self, input_id):
        if input_id == SAMPLE_ID:
            path = self.root / "data/samples/01_HouseIndoor.jpg"
            if not path.is_file():
                raise FileNotFoundError("Official sample is unavailable; upload a JPEG/PNG")
            return {"id": input_id, "name": "Official indoor sample", "path": path}
        if not ID.fullmatch(input_id):
            raise ValueError("Invalid input ID")
        record = read_json(self.uploads / (input_id + ".json"))
        suffix = record["suffix"]
        if suffix not in {".jpg", ".jpeg", ".png"}:
            raise ValueError("Unsupported stored input")
        return {**record, "path": self.uploads / (input_id + suffix)}

    def create_job(self, image, assume_upright=False):
        job_id = uuid.uuid4().hex
        directory = self.job_dir(job_id)
        directory.mkdir()
        record = {"id": job_id, "input_id": image["id"], "name": image["name"],
                  "input_suffix": image["path"].suffix.lower(), "status": "queued",
                  "stage": "Queued for GPU", "created_utc": now(),
                  "assume_upright": assume_upright, "error": None}
        write_json(directory / "job.json", record)
        return record

    def recover(self):
        for path in self.jobs.glob("*/job.json"):
            record = read_json(path)
            if record["status"] in {"running", "queued"}:
                self.update(record["id"], status="failed", stage="Interrupted",
                            error="Server stopped during this run. Generate a new run to retry.")

    def baseline(self):
        full = self.root / "artifacts/moge2-houseindoor-001"
        simplified = self.root / "artifacts/moge2-houseindoor-003-simplified"
        if not all((full / name).is_file() for name in ["metrics.json", "reconstruction_metadata.json", "scene.glb", "room.json"]):
            return None
        if not (simplified / "scene.glb").is_file():
            return None
        a, b = read_json(full / "reconstruction_metadata.json"), read_json(simplified / "reconstruction_metadata.json")
        if a["input_rgb_sha256"] != b["input_rgb_sha256"] or a["checkpoint_sha256"] != b["checkpoint_sha256"]:
            return None
        return full, simplified

    def asset(self, run_id, key):
        if key not in FILES:
            raise ValueError("Unknown artifact")
        if run_id == BASELINE_ID:
            pair = self.baseline()
            if pair is None:
                raise FileNotFoundError("Saved baseline unavailable")
            full, simplified = pair
            if key == "simplified_mesh":
                return simplified / "scene.glb"
            if key == "export":
                raise FileNotFoundError("Use individual exports for the saved baseline")
            if key == "metrics":
                return full / "metrics.json"
            relative = FILES[key].removeprefix("full/")
            return full / relative
        job = self.job(run_id)
        if job["status"] != "completed":
            raise ValueError("Artifacts are available only after successful completion")
        relative = FILES[key]
        if key == "rgb":
            relative = "full/input_original" + job["input_suffix"]
        return self.job_dir(run_id) / relative

    def result(self, run_id):
        if run_id == BASELINE_ID:
            full, simplified = self.baseline() or (None, None)
            if full is None:
                raise FileNotFoundError("Saved baseline unavailable")
            metrics, lod = read_json(full / "metrics.json"), read_json(simplified / "metrics.json")
            result = {"id": run_id, "name": "Official indoor · measured baseline",
                      "kind": "saved_baseline", "total_processing_seconds": metrics["timings_seconds"]["total_reconstruction"],
                      "total_processing_scope": "Recorded baseline full pipeline; simplified mesh measured in a separate real run",
                      "metrics": metrics, "simplified_geometry": lod["geometry"], "room": read_json(full / "room.json")}
        else:
            job = self.job(run_id)
            if job["status"] != "completed":
                raise ValueError("Run is not complete")
            directory = self.job_dir(run_id)
            demo = read_json(directory / "demo_metrics.json")
            result = {"id": run_id, "name": job["name"], "kind": "generated",
                      "total_processing_seconds": demo["total_processing_seconds"],
                      "total_processing_scope": demo["total_processing_scope"],
                      "metrics": read_json(directory / "full/metrics.json"),
                      "simplified_geometry": demo["simplified_geometry"],
                      "room": read_json(directory / "full/room.json")}
        result["files"] = {key: f"/api/runs/{run_id}/files/{key}" for key in FILES
                           if not (run_id == BASELINE_ID and key == "export")}
        return result
