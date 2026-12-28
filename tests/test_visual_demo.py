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
        shutil.copyfile(ROOT / "configs/mapanything.json", self.root / "configs/mapanything.json")
        self.app = create_app(self.root)
        self.client_context = TestClient(self.app)
        self.client = self.client_context.__enter__()

    def tearDown(self):
        self.client_context.__exit__(None, None, None)
        self.temp.cleanup()

    def test_real_frontend_serves_without_external_cdn(self):
        response = self.client.get("/reconstruction")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Generate 3D Room", response.text)
        self.assertIn("/vendor/three/", response.text)
        self.assertNotIn("cdn.jsdelivr", response.text)
        self.assertEqual(self.client.get("/static/app.js").status_code, 200)

    def test_phase1c_separate_page_and_missing_runtime_is_not_mock_success(self):
        response = self.client.get('/phase1c')
        self.assertEqual(response.status_code, 200)
        self.assertIn('/static/phase1c/app.js', response.text)
        self.assertEqual(self.client.post('/api/phase1c/segment', json={'input_id':'missing'}).status_code,503)
        self.assertEqual(self.client.get('/api/phase1c/jobs/invalid').status_code,404)
        self.assertEqual(self.client.get('/api/phase1c/jobs/'+'a'*32+'/files/worker.log').status_code,404)

    def test_phase1c_rejects_invalid_selection_and_inference_options(self):
        for selected in [[], [True], ['1'], list(range(65))]:
            self.assertEqual(self.client.post('/api/phase1c/remove',json={
                'segmentation_id':'a'*32,'selected_ids':selected}).status_code,422)
        for change in [{'threshold':0}, {'threshold':1}, {'threshold':'NaN'}, {'categories':'a'*601}]:
            self.assertEqual(self.client.post('/api/phase1c/segment',json={'input_id':'a'*32,**change}).status_code,422)

    def test_phase1c_respects_shared_gpu_lock_without_starting_a_worker(self):
        from io import BytesIO
        from PIL import Image
        import os
        image = BytesIO(); Image.new('RGB',(64,64),'white').save(image,format='PNG')
        uploaded = self.client.post('/api/uploads',files={'file':('boundary-fixture.png',image.getvalue(),'image/png')}).json()
        # Presence marker only: lock rejection must occur before any execution.
        interpreter = self.root / ('.venv-defurnish/Scripts/python.exe' if os.name == 'nt' else '.venv-defurnish/bin/python')
        interpreter.parent.mkdir(parents=True); interpreter.touch()
        self.app.state.runner.gpu_lock.acquire()
        try:
            self.assertEqual(self.client.post('/api/phase1c/segment',json={'input_id':uploaded['id']}).status_code,409)
            self.assertEqual(list(self.app.state.object_jobs.directory.iterdir()),[])
        finally:
            self.app.state.runner.gpu_lock.release()

    def test_phase1c_removal_registry_is_explicit_and_missing_models_disabled(self):
        entries=self.client.get('/api/phase1c/models').json()
        self.assertEqual({m['id'] for m in entries},{'sd-controlnet','lama','powerpaint','sdxl','objectclear','flux-fill'})
        self.assertTrue(all(not m['available'] for m in entries))
        response=self.client.post('/api/phase1c/remove',json={
            'segmentation_id':'a'*32,'selected_ids':[1],'grow':20,'model':'../unapproved'})
        self.assertEqual(response.status_code,422)

    def test_background_prompt_contract_and_unsupported_models(self):
        from services.api.visual_demo.object_removal import RemoveRequest
        from pydantic import ValidationError
        body=dict(segmentation_id='a'*32,selected_ids=[1])
        self.assertEqual(RemoveRequest(**body).background_prompt,'')
        self.assertEqual(RemoveRequest(**body,background_prompt='white wall').background_prompt,'white wall')
        with self.assertRaises(ValidationError):RemoveRequest(**body,background_prompt='a'*401)
        self.assertEqual(self.client.post('/api/phase1c/remove',json={**body,'model':'lama','background_prompt':'white wall'}).status_code,422)

    def test_vlm_suggestion_requires_selection_and_real_runtime(self):
        for selected in [[],[True],['1'],list(range(65))]:
            self.assertEqual(self.client.post('/api/phase1c/suggest',json={'segmentation_id':'a'*32,'selected_ids':selected}).status_code,422)
        self.assertEqual(self.client.post('/api/phase1c/suggest',json={'segmentation_id':'a'*32,'selected_ids':[1]}).status_code,503)
        self.assertEqual(self.client.post('/api/phase1c/suggest',json={'segmentation_id':'a'*32,'selected_ids':[1],'url':'https://example.org'}).status_code,422)

    def test_new_model_capabilities_and_unavailable_runtime_fail_before_inference(self):
        entries={m['id']:m for m in self.client.get('/api/phase1c/models').json()}
        self.assertTrue(entries['sdxl']['supports_prompt'])
        self.assertFalse(entries['objectclear']['supports_prompt'])
        body=dict(segmentation_id='a'*32,selected_ids=[1])
        self.assertEqual(self.client.post('/api/phase1c/remove',json={**body,'model':'objectclear','background_prompt':'white wall'}).status_code,422)
        self.assertEqual(self.client.post('/api/phase1c/remove',json={**body,'model':'flux-fill'}).status_code,503)
        entries=self.client.get('/api/phase1c/vlm-models').json()
        self.assertEqual({m['id'] for m in entries},{'smolvlm','qwen2b','qwen4b'})
        self.assertTrue(all(not m['available'] for m in entries))
        for model in ('qwen2b','qwen4b'):
            self.assertEqual(self.client.post('/api/phase1c/suggest',json={**body,'model':model}).status_code,503)
        self.assertEqual(self.client.post('/api/phase1c/suggest',json={**body,'model':'remote-url'}).status_code,422)

    def test_qwen_prompt_preserves_empty_room_intent_and_bounds_generated_context(self):
        from ml.defurnishing.advanced_models import composed_prompt
        prompt=composed_prompt('Gray carpet, pale walls and daylight. '*100)
        self.assertLessEqual(len(prompt),400)
        self.assertIn('Empty unfurnished room',prompt)
        self.assertIn('no furniture or loose objects',prompt)
        self.assertIn('Gray carpet',prompt)
        self.assertNotIn('orange',prompt)
        self.assertTrue(prompt.endswith('.'))

    def test_vlm_draft_does_not_adopt_furniture_or_offtopic_answers(self):
        from ml.defurnishing.background_vlm import reviewable_answers
        text,rejected=reviewable_answers(['The wall is orange.','There is a black TV.','The picture is dark.'])
        self.assertEqual(text,'The wall is orange.')
        self.assertEqual(rejected,[1,2])
        self.assertEqual(reviewable_answers(['The wall is orange.','There are windows on the floor.','A lamp.'])[0],'The wall is orange.')
        self.assertEqual(reviewable_answers(['A chair.','A table.','A lamp.'])[0],'')

    def test_empty_room_prompt_has_actionable_intent_and_bounded_context(self):
        from ml.defurnishing.background_vlm import empty_room_prompt
        prompt=empty_room_prompt('The wall is orange.')
        self.assertIn('Empty unfurnished room',prompt)
        self.assertIn('clean floor and ceiling',prompt)
        self.assertIn('no furniture or loose objects',prompt)
        self.assertIn('The wall is orange.',prompt)
        self.assertLessEqual(len(empty_room_prompt('orange wall '*200)),400)

    def test_manual_room_editor_is_separate_from_reconstruction(self):
        for url in ['/', '/room-editor']:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertIn('room-editor/app.js', response.text)
            self.assertIn('/reconstruction', response.text)
            self.assertIn('/vendor/three/', response.text)
        model = self.client.get('/static/room-editor/model.mjs')
        self.assertEqual(model.status_code, 200)
        self.assertIn('javascript', model.headers['content-type'])

    def test_unsupported_and_corrupt_uploads_rejected(self):
        self.assertEqual(self.client.post("/api/uploads", files={"file": ("bad.exe", b"invalid")}).status_code, 415)
        self.assertEqual(self.client.post("/api/uploads", files={"file": ("corrupt.jpg", b"invalid JPEG")}).status_code, 422)
        self.assertEqual(list((self.root / "data/visual-demo/uploads").glob("*")), [])

    def test_phase1b_is_separate_and_requires_actual_completed_sources(self):
        page = self.client.get('/phase1b')
        self.assertEqual(page.status_code, 200)
        self.assertIn('/static/phase1b/app.js', page.text)
        self.assertIn('target="_blank"', page.text)
        self.assertEqual(self.client.get('/api/phase1b/proposals').json(), [])
        self.assertEqual(self.client.post('/api/phase1b/proposals', json={'run_id': 'unknown'}).status_code, 404)
        for url in ['/api/phase1b/reviews/unknown', '/api/phase1b/proposals/unknown']:
            self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post('/api/phase1b/jobs', json={'input_ids': []}).status_code, 422)

    def test_missing_weights_never_returns_a_mock_success(self):
        response = self.client.post("/api/jobs", json={"input_id": "official-houseindoor"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.client.get("/api/runs").json(), [])

    def test_main_model_scan_rejects_unsupported_input_and_missing_runtime(self):
        shutil.copyfile(ROOT / 'configs/models.json', self.root / 'configs/models.json')
        body = {'model_id': 'da3-base', 'input_ids': ['first', 'second'], 'mode': 'multi', 'same_scene': True}
        self.assertEqual(self.client.post('/api/demo/jobs', json=body).status_code, 422)
        for change in [{'input_ids': ['first', 'first']}, {'same_scene': False}, {'model_id': 'moge2'}, {'model_id': 'unknown'}]:
            with self.subTest(change=change):
                self.assertEqual(self.client.post('/api/demo/jobs', json={**body, **change}).status_code, 422)
        self.assertEqual(self.client.get('/api/demo/runs').json(), [])
        self.assertEqual(self.client.get('/api/demo/runs/EXP-unknown').status_code, 404)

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

    def test_multiview_rejects_invalid_counts_and_unconfirmed_scene(self):
        for ids in ([], ["a"], ["a", "a"], ["a", "b", "c", "d", "e"]):
            self.assertEqual(self.client.post("/api/jobs", json={"mode": "multi", "input_ids": ids}).status_code, 422)
        self.assertEqual(self.client.post("/api/jobs", json={"mode": "multi", "input_ids": ["a", "b"]}).status_code, 422)
        self.assertEqual(self.client.post("/api/jobs", json={"mode": "multi", "input_ids": ["a", "b"], "same_scene": True}).status_code, 503)

    def test_case_registry_persists_and_does_not_accept_missing_inputs(self):
        from PIL import Image
        directory = self.root / "data/samples"
        directory.mkdir(parents=True)
        Image.new("RGB", (32, 32)).save(directory / "01_HouseIndoor.jpg")
        response = self.client.post("/api/cases", json={"name": "Boundary fixture", "input_ids": ["official-houseindoor"]})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.get("/api/cases").json()[0]["id"], response.json()["id"])
        self.assertEqual(self.client.post("/api/cases", json={"name": "Missing", "input_ids": ["not-an-id"]}).status_code, 404)
        self.assertEqual(self.client.get("/api/comparisons").json()["rows"], [])


if __name__ == "__main__":
    unittest.main()
