"""Loopback FastAPI app for real Phase 1 reconstruction and existing artifacts."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from functools import lru_cache
import json
import mimetypes
import os
from pathlib import Path
import subprocess
import sys
import threading
import uuid
from typing import Literal

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .storage import BASELINE_ID, SAMPLE_ID, Store, read_json, write_json

ROOT = Path(__file__).resolve().parents[3]
STATIC = Path(__file__).resolve().parent / "static"
MAX_UPLOAD = 20 * 1024 * 1024


class GenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    input_id: str | None = None
    input_ids: list[str] | None = None
    mode: Literal["quick", "multi"] = "quick"
    case_id: str | None = None
    same_scene: bool = False
    assume_upright: bool = False


class CaseRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    input_ids: list[str]
    same_scene: bool = False


class JobRunner:
    def __init__(self, store):
        self.store = store
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="spacelens-gpu")
        self.lock = threading.Lock()
        self.active = False
        self.gpu_lock = threading.Lock()

    def submit(self, image, assume_upright, mode="quick", images=None, case_id=None):
        with self.lock:
            if self.active or not self.gpu_lock.acquire(blocking=False):
                raise HTTPException(409, "GPU đang xử lý một ảnh. Hãy chờ lượt chạy hiện tại hoàn tất.")
            job = self.store.create_job(image, assume_upright, mode, images, case_id)
            self.active = True
            self.pool.submit(self.execute, job["id"])
        return job

    def execute(self, job_id):
        try:
            directory = self.store.job_dir(job_id)
            job = self.store.job(job_id)
            interpreter = sys.executable
            if job.get("mode") == "multi":
                interpreter = str(self.store.root / (".venv-mapanything/Scripts/python.exe" if os.name == "nt" else ".venv-mapanything/bin/python"))
            with (directory / "worker.log").open("w", encoding="utf-8") as log:
                result = subprocess.run([interpreter, "-m", "services.api.visual_demo.worker", "--job-id", job_id],
                                        cwd=self.store.root, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=600, env={**os.environ, "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
            if result.returncode and self.store.job(job_id)["status"] != "failed":
                self.store.update(job_id, status="failed", stage="Failed", error="GPU worker exited; see local worker.log")
        except Exception as error:
            self.store.update(job_id, status="failed", stage="Failed", error=type(error).__name__ + ": " + str(error))
        finally:
            with self.lock:
                self.active = False
                self.gpu_lock.release()


@lru_cache(maxsize=1)
def gpu_info():
    try:
        import torch
    except ImportError:
        return {"cuda_available": False, "gpu": None, "torch": "not installed"}
    available = torch.cuda.is_available()
    return {"cuda_available": available, "gpu": torch.cuda.get_device_name(0) if available else None,
            "torch": torch.__version__}


def create_app(root=None):
    mimetypes.add_type('application/javascript', '.mjs')
    root = Path(root or ROOT)
    store = Store(root)
    runner = JobRunner(store)
    from services.api.lab.manager import Laboratory
    lab = Laboratory(root, runner.gpu_lock)

    @asynccontextmanager
    async def lifespan(app):
        store.recover()
        lab.recover()
        object_jobs.recover()
        yield
        object_jobs.pool.shutdown(wait=True, cancel_futures=True)
        lab.close()
        runner.pool.shutdown(wait=True, cancel_futures=True)

    app = FastAPI(title="SpaceLens Phase 1 Visual Demo", lifespan=lifespan)
    from .object_removal import register
    object_jobs = register(app, store, runner, STATIC)
    app.state.store, app.state.runner = store, runner
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

    @app.middleware("http")
    async def local_requests(request: Request, call_next):
        origin = request.headers.get("origin")
        if origin and origin != str(request.base_url).rstrip("/"):
            return JSONResponse({"detail": "Only same-origin local requests are accepted"}, 403)
        upload_limit = 129 * 1024 * 1024 if request.url.path == '/api/lab/references' else MAX_UPLOAD + 1024 * 1024
        if request.method == "POST" and int(request.headers.get("content-length", "0")) > upload_limit:
            return JSONResponse({"detail": "Upload tối đa 20 MiB"}, 413)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.get("/")
    @app.get("/room-editor")
    def index():
        return FileResponse(STATIC / "room-editor/index.html")

    @app.get("/reconstruction")
    def reconstruction():
        return FileResponse(STATIC / "index.html")

    @app.get("/phase1b")
    def phase1b():
        return FileResponse(STATIC / 'phase1b/index.html')

    @app.get("/api/health")
    def health():
        config = read_json(root / "configs/moge2.json")
        return {**gpu_info(), "checkpoint_available": (root / config["checkpoint_local"]).is_file(),
                "source_available": (root / ".cache/vendor/MoGe/moge/model/v2.py").is_file(),
                "viewer_assets_available": (root / ".cache/visual-demo/three/build/three.module.js").is_file(),
                "busy": runner.active or runner.gpu_lock.locked(), "local_only": True}

    @app.get("/api/multiview/health")
    def multiview_health():
        return {"environment_available": (root / (".venv-mapanything/Scripts/python.exe" if os.name == "nt" else ".venv-mapanything/bin/python")).is_file(),
                "checkpoint_available": (root / "models/map-anything-apache-v1/model.safetensors").is_file(),
                "model": "MapAnything Apache V1", "max_views": 4}

    @app.get("/api/cases")
    def cases():
        return store.cases()

    @app.post("/api/cases", status_code=201)
    def create_case(body: CaseRequest):
        if not body.name.strip() or len(body.name) > 100 or not 1 <= len(body.input_ids) <= 4 or len(set(body.input_ids)) != len(body.input_ids):
            raise HTTPException(422, "Test case cần tên và 1–4 ảnh riêng biệt.")
        try:
            return store.create_case(body.name.strip(), body.input_ids, body.same_scene)
        except (ValueError, OSError):
            raise HTTPException(404, "Test case chứa input không có sẵn")

    @app.get("/api/inputs")
    def inputs():
        try:
            image = store.input(SAMPLE_ID)
            return [{"id": image["id"], "name": image["name"], "url": f"/api/inputs/{SAMPLE_ID}/image"}]
        except FileNotFoundError:
            return []

    @app.get("/api/inputs/{input_id}/image")
    def input_image(input_id: str):
        try:
            return FileResponse(store.input(input_id)["path"])
        except (ValueError, OSError):
            raise HTTPException(404, "Input image not found")

    @app.post("/api/uploads", status_code=201)
    async def upload(file: UploadFile = File(...)):
        from PIL import Image, ImageOps, UnidentifiedImageError
        filename = Path((file.filename or "").replace("\\", "/")).name
        suffix = Path(filename).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png"}:
            await file.close()
            raise HTTPException(415, "Chỉ hỗ trợ JPEG hoặc PNG; chuyển HEIC sang JPEG trước khi upload.")
        input_id = uuid.uuid4().hex
        path = store.uploads / (input_id + suffix)
        try:
            size = 0
            with path.open("wb") as output:
                while block := await file.read(65536):
                    size += len(block)
                    if size > MAX_UPLOAD:
                        raise HTTPException(413, "Upload tối đa 20 MiB")
                    output.write(block)
            with Image.open(path) as image:
                if image.format not in {"JPEG", "PNG"}:
                    raise ValueError("Nội dung file phải là JPEG hoặc PNG")
                if image.width * image.height > 50_000_000:
                    raise ValueError("Ảnh tối đa 50 megapixels")
                image.verify()
            with Image.open(path) as image:
                oriented = ImageOps.exif_transpose(image)
                width, height = oriented.size
                if min(width, height) < 32 or not .5 <= width / height <= 2:
                    raise ValueError("Ảnh cần ít nhất 32 px mỗi chiều và tỷ lệ từ 1:2 đến 2:1")
        except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError) as error:
            path.unlink(missing_ok=True)
            raise HTTPException(422, str(error) if isinstance(error, ValueError) else "Ảnh lỗi hoặc không đọc được")
        except HTTPException:
            path.unlink(missing_ok=True)
            raise
        finally:
            await file.close()
        record = {"id": input_id, "name": filename, "suffix": suffix, "size_bytes": size,
                  "width": width, "height": height}
        write_json(store.uploads / (input_id + ".json"), record)
        return {**record, "url": f"/api/inputs/{input_id}/image"}

    @app.post("/api/jobs", status_code=202)
    def generate(body: GenerateRequest):
        ids = body.input_ids or ([body.input_id] if body.input_id else [])
        if len(set(ids)) != len(ids) or (body.mode == "quick" and len(ids) != 1) or (body.mode == "multi" and not 2 <= len(ids) <= 4):
            raise HTTPException(422, "Quick Scan cần 1 ảnh; Multi-View cần 2–4 ảnh riêng biệt.")
        config = read_json(root / ("configs/mapanything.json" if body.mode == "multi" else "configs/moge2.json"))
        checkpoint = root / config["checkpoint_local"]
        if body.mode == "multi":
            checkpoint /= "model.safetensors"
            if not body.same_scene:
                raise HTTPException(422, "Xác nhận các ảnh Multi-View thuộc cùng một phòng.")
        if not checkpoint.is_file():
            script = "prepare_mapanything.py" if body.mode == "multi" else "prepare_moge2.py"
            raise HTTPException(503, f"Thiếu checkpoint local; chạy scripts/{script} trước.")
        try:
            images = [store.input(input_id) for input_id in ids]
        except (ValueError, OSError):
            raise HTTPException(404, "Hãy chọn hoặc upload ảnh hợp lệ trước.")
        if body.case_id:
            case = next((case for case in store.cases() if case["id"] == body.case_id), None)
            if not case or any(input_id not in case["input_ids"] for input_id in ids):
                raise HTTPException(422, "Input không thuộc test case đã chọn.")
        return runner.submit(images[0], body.assume_upright, body.mode, images, body.case_id)

    @app.get("/api/jobs/{job_id}")
    def job_status(job_id: str):
        try:
            return store.job(job_id)
        except (ValueError, OSError):
            raise HTTPException(404, "Job not found")

    @app.get("/api/runs")
    def runs():
        records = []
        if store.baseline():
            records.append({"id": BASELINE_ID, "name": "Official indoor · measured baseline", "kind": "saved_baseline"})
        for path in sorted(store.jobs.glob("*/job.json"), reverse=True):
            record = read_json(path)
            if record["status"] == "completed":
                records.append({"id": record["id"], "name": record["name"], "kind": "generated", "created_utc": record["created_utc"],
                                "mode": record.get("mode", "quick"), "case_id": record.get("case_id")})
        return records

    @app.get("/api/experiments")
    def experiments():
        return store.experiments()

    @app.get("/api/comparisons")
    def comparisons():
        rows = []
        for path in store.jobs.glob("*/job.json"):
            job = read_json(path)
            if job["status"] != "completed":
                continue
            result = store.result(job["id"])
            metrics = result["metrics"]
            rows.append({"id": job["id"], "case_id": job.get("case_id"), "name": job["name"],
                         "mode": job.get("mode", "quick"), "views": len(job.get("input_ids", [job["input_id"]])),
                         "inference_seconds": metrics["timings_seconds"]["inference"],
                         "total_processing_seconds": result["total_processing_seconds"],
                         "gpu_peak_allocated_bytes": metrics["gpu_peak_allocated_bytes"],
                         "geometry": metrics["geometry"], "coverage_proxies": metrics.get("coverage_proxies"),
                         "accuracy": None, "ground_truth_evaluated": False})
        return {"rows": rows, "limitation": "Measured compute/support only; point counts are not room coverage or accuracy. Compare matched cases/settings."}

    @app.get("/api/runs/{run_id}")
    def result(run_id: str):
        try:
            return store.result(run_id)
        except (ValueError, OSError):
            raise HTTPException(404, "Completed reconstruction not found")

    @app.get("/api/runs/{run_id}/files/{key}")
    def artifact(run_id: str, key: str, download: bool = False):
        try:
            path = store.asset(run_id, key)
            if not path.is_file():
                raise FileNotFoundError()
            filename = {"full_mesh": "scene-full.glb", "simplified_mesh": "scene-simplified.glb"}.get(key, path.name)
            return FileResponse(path, filename=filename if download else None)
        except (ValueError, OSError):
            raise HTTPException(404, "Artifact not found")

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    vendor = ROOT / ".cache/visual-demo/three"
    if not vendor.is_dir():
        vendor = root / ".cache/visual-demo/three"
    if vendor.is_dir():
        app.mount("/vendor/three", StaticFiles(directory=vendor), name="three")
    from services.api.lab.routes import mount
    mount(app, lab, root)
    from services.api.visual_demo.model_bridge import mount as mount_models
    demo = mount_models(app, root, store, lab, runs, result)
    from services.api.visual_demo.proposals import mount as mount_proposals
    mount_proposals(app, root, store, demo['result'], lambda body: generate(GenerateRequest(**body)))
    return app
