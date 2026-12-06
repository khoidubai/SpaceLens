"""Local API boundary tests; actual GPU/browser E2E is a separate executed check."""
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

HAS_DEMO = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx", "PIL"))
if HAS_DEMO:
    from fastapi.testclient import TestClient
    from services.api.visual_demo.app import create_app
    from services.api.visual_demo.storage import Store

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(HAS_DEMO, "Visual demo dependencies required")
class VisualDemoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "configs").mkdir()
        shutil.copyfile(ROOT / "configs/moge2.json", self.root / "configs/moge2.json")
        self.app = create_app(self.root)
        self.client_context = TestClient(self.app)
        self.client = self.client_context.__enter__()

    def tearDown(self):
        self.client_context.__exit__(None, None, None)
        self.temp.cleanup()

    def test_real_frontend_serves_without_external_cdn(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Generate 3D Room", response.text)
        self.assertIn("/vendor/three/", response.text)
        self.assertNotIn("cdn.jsdelivr", response.text)
        self.assertEqual(self.client.get("/static/app.js").status_code, 200)

    def test_unsupported_and_corrupt_uploads_rejected(self):
        self.assertEqual(self.client.post("/api/uploads", files={"file": ("bad.exe", b"invalid")}).status_code, 415)
        self.assertEqual(self.client.post("/api/uploads", files={"file": ("corrupt.jpg", b"invalid JPEG")}).status_code, 422)
        self.assertEqual(list((self.root / "data/visual-demo/uploads").glob("*")), [])

    def test_missing_weights_never_returns_a_mock_success(self):
        response = self.client.post("/api/jobs", json={"input_id": "official-houseindoor"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.client.get("/api/runs").json(), [])

    def test_artifact_and_input_paths_cannot_escape_allowlist(self):
        for path in ("/api/jobs/not-a-job", "/api/inputs/not-an-id/image",
                     "/api/runs/unknown/files/metadata", "/api/runs/unknown/files/README.md"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)
        with self.assertRaises(ValueError):
            self.app.state.store.job_dir("../../outside")

    def test_other_origins_and_hosts_rejected(self):
        response = self.client.post("/api/jobs", json={"input_id": "official-houseindoor"}, headers={"Origin": "https://other.example"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.get("/", headers={"Host": "other.example"}).status_code, 400)

    def test_restart_marks_incomplete_job_failed(self):
        store = Store(self.root)
        record = store.create_job({"id": "a" * 32, "name": "interrupted-job-test", "path": Path("absent.jpg")})
        store.recover()
        self.assertEqual(store.job(record["id"])["status"], "failed")
        with self.assertRaises(ValueError):
            store.asset(record["id"], "full_mesh")


if __name__ == "__main__":
    unittest.main()
