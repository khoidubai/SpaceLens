"""Loopback FastAPI app for real Phase 1 reconstruction and existing artifacts."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import uuid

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
    input_id: str
    assume_upright: bool = False


class JobRunner:
    def __init__(self, store):
        self.store = store
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="spacelens-gpu")
        self.lock = threading.Lock()
        self.active = False

    def submit(self, image, assume_upright):
        with self.lock:
            if self.active:
                raise HTTPException(409, "GPU đang xử lý một ảnh. Hãy chờ lượt chạy hiện tại hoàn tất.")
            job = self.store.create_job(image, assume_upright)
            self.active = True
            self.pool.submit(self.execute, job["id"])
        return job

    def execute(self, job_id):
        try:
            directory = self.store.job_dir(job_id)
            with (directory / "worker.log").open("w", encoding="utf-8") as log:
                result = subprocess.run([sys.executable, "-m", "services.api.visual_demo.worker", "--job-id", job_id],
                                        cwd=self.store.root, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=300, env={**os.environ, "CUBLAS_WORKSPACE_CONFIG": ":4096:8"})
            if result.returncode and self.store.job(job_id)["status"] != "failed":
                self.store.update(job_id, status="failed", stage="Failed", error="GPU worker exited; see local worker.log")
        except Exception as error:
            self.store.update(job_id, status="failed", stage="Failed", error=type(error).__name__ + ": " + str(error))
        finally:
            with self.lock:
                self.active = False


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
    root = Path(root or ROOT)
    store = Store(root)
    runner = JobRunner(store)

    @asynccontextmanager
    async def lifespan(app):
        store.recover()
        yield
        runner.pool.shutdown(wait=True, cancel_futures=True)

    app = FastAPI(title="SpaceLens Phase 1 Visual Demo", lifespan=lifespan)
    app.state.store, app.state.runner = store, runner
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

    @app.middleware("http")
    async def local_requests(request: Request, call_next):
        origin = request.headers.get("origin")
        if origin and origin != str(request.base_url).rstrip("/"):
            return JSONResponse({"detail": "Only same-origin local requests are accepted"}, 403)
        if request.method == "POST" and int(request.headers.get("content-length", "0")) > MAX_UPLOAD + 1024 * 1024:
            return JSONResponse({"detail": "Upload tối đa 20 MiB"}, 413)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/health")
    def health():
        config = read_json(root / "configs/moge2.json")
        return {**gpu_info(), "checkpoint_available": (root / config["checkpoint_local"]).is_file(),
                "source_available": (root / ".cache/vendor/MoGe/moge/model/v2.py").is_file(),
                "viewer_assets_available": (root / ".cache/visual-demo/three/build/three.module.js").is_file(),
                "busy": runner.active, "local_only": True}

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
        config = read_json(root / "configs/moge2.json")
        if not (root / config["checkpoint_local"]).is_file():
            raise HTTPException(503, "Thiếu checkpoint local; chạy scripts/prepare_moge2.py trước.")
        try:
            image = store.input(body.input_id)
        except (ValueError, OSError):
            raise HTTPException(404, "Hãy chọn hoặc upload ảnh hợp lệ trước.")
        return runner.submit(image, body.assume_upright)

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
                records.append({"id": record["id"], "name": record["name"], "kind": "generated", "created_utc": record["created_utc"]})
        return records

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
    vendor = root / ".cache/visual-demo/three"
    if vendor.is_dir():
        app.mount("/vendor/three", StaticFiles(directory=vendor), name="three")
    return app
