# Phase 1 Visual Demo — local FastAPI and Three.js

As of PHASE1A-001, `/` opens the manual parametric room editor described in
[Phase1A](PHASE1A.md). This retained real reconstruction demo is at
**http://127.0.0.1:8765/reconstruction**; its APIs/worker profiles and `/lab`
remain available for1B. Historical root-page references below describe the
earlier demo placement; use `/reconstruction` for those instructions now.

The executed extension now includes **Quick Scan (MoGe-2)** and **Multi-View Scan
(MapAnything Apache V1)**, named test cases, multiple-image upload, per-view depth,
camera poses, failure history and measured comparisons. See [multi-view setup](MULTIVIEW.md),
[actual pilot results](../research/experiments/PHASE1_MULTIVIEW_001.md) and
[final Windows handoff](handoffs/MULTIVIEW-001-windows-02.md). The instructions below
describe the retained Quick Scan baseline; both modes share the local viewer.

Open **http://127.0.0.1:8765/** on Windows while the local server is running.
This app extends the existing repository/pipeline. All reconstruction data comes
from saved measured artifacts or an actual new MoGe-2 run, never a mock response.
The Three.js runtime is cached and served locally; room images are not sent to
external inference or visualization services.

## Setup and start

Use the existing Windows inference environment and pinned checkpoint/source:

```powershell
.\.venv-moge2\Scripts\python.exe -m pip install -r environments/windows/visual-demo/requirements.lock
python scripts/prepare_visual_demo.py
.\.venv-moge2\Scripts\python.exe scripts/serve_visual_demo.py
```

The complete demo lock extends the original inference environment. The historical
baseline lock and original experiment outputs are preserved. Asset preparation
fetches Three.js 0.180.0 from npm, verifies SHA-512 and extracts only the listed
modules/license into ignored `.cache/visual-demo/three/`. After setup, normal
runtime needs no CDN or external network request. Node/npm/bundling are not needed.

The launcher binds **127.0.0.1 only**, port 8765 by default, one Uvicorn worker.
Use `--port` for another free loopback port. A foreground launch stops with Ctrl+C.
When started as a hidden Windows process for the user, PID/log details are kept
in `.cache/visual-demo/server.json` and `artifacts/visual-demo/`; verify the process
belongs to this project before stopping that PID. Keep the server running for
the user's requested direct browser access. It does not automatically restart
after a computer reboot.

## Using the demo

1. Upload a real JPEG/PNG or choose the official indoor sample. The RGB panel
   shows the original uploaded bytes, not an AI-generated replacement. Limits:
   20 MiB, 50 MP, minimum side 32 px and aspect ratio between 1:2 and 2:1.
   Convert HEIC to JPEG first. EXIF orientation is respected by the pipeline.
2. Click **Generate 3D Room**. A durable job runs the real pinned MoGe-2 pipeline
   in a separate local Python process. One active GPU job is accepted at a time;
   another request gets 409 rather than loading another model concurrently.
   Progress text reflects completed/current stages, without invented percentages.
3. Inspect RGB vs depth, then select Full mesh, Simplified, or Point cloud. Drag
   to orbit, scroll to zoom, right-drag to pan and use Reset camera to refit.
   Wireframe is available on meshes. Switching modes preserves the viewpoint.
4. Metrics display actual inference time, total processing, PyTorch allocated
   peak, point count, selected mesh triangles and selected GLB/PLY file size.
5. Inspect partial room candidates and expand room.json. Unknown dimensions
   remain null/“Chưa xác định”. Upright camera is an optional explicit assumption
   and defaults OFF. It is not IMU evidence or calibration.
6. Export individual GLB/PLY/NPY/JSON files or the generated run's complete ZIP.
   Saved historical baseline exports are individual files; a newly generated run
   includes a verified ZIP with full maps, original image, both meshes and hashes.

The initial saved baseline, when present, is explicitly labeled as a saved
measured result. Selecting it never masquerades as a fresh inference. Choosing
a new input clears the previous result before generation.

## Processing and artifact contract

One real inference generates full maps/mesh via ml/reconstruction/pipeline.py.
Simplification reuses those exact cached points, depth, validity and RGB with the
same grid meshing implementation, requesting at most 20,000 faces. No second
model inference is used to create LOD. Room estimation uses the existing module
and JSON Schema. Original arrays/scale are preserved.

Raw PLY is OpenCV RH right/down/forward. The browser applies diag(1,-1,-1) to
point positions to match the existing glTF RH right/up/backward meshes. Display
camera fitting does not recenter or rescale the source geometry. The app adds
no synthetic floor, completed walls, fixed dimensions or hidden surfaces.

Generated outputs live in ignored `artifacts/visual-demo/jobs/<uuid>/`:

- `full/`: original image, canonical RGB, depth/point/mask/normal arrays,
  full colored PLY/GLB, original pipeline metrics/camera/provenance and room.json.
- `simplified/scene.glb`: geometry derived from that same prediction.
- `demo_metrics.json`: LOD/room/export stage times and total worker processing.
- `results.zip`: exports plus SHA-256 index and measured report.
- `job.json`, `worker.log`: actual status/errors; interrupted jobs are marked
  failed on server restart. Failed output is never returned as successful data.

Uploads are ignored under `data/visual-demo/uploads/` with random IDs and local
metadata. The HTTP API accepts IDs and artifact keys, never arbitrary filesystem
paths. Same-origin/loopback host checks and an artifact allowlist prevent the
viewer from exposing the rest of the repository. This is a local research demo,
not an authenticated multi-user/public hosting service.

“Inference” is the original CUDA-synchronized pipeline metric. Generated “Total
processing” includes worker imports, the full pipeline, LOD, room estimation and
ZIP preparation, excluding queue/upload and final report writing. The saved
baseline total retains its historical scope, clearly labeled. GPU numbers are
the PyTorch process allocator peak and exclude driver/desktop memory. No metric
accuracy or complete room dimensions are established by these timing checks.

## Main-page model and language controls (DEMO-002)

On `/`, choose Quick Scan (one input) or Multi-View Scan (2–4 distinct views),
then use **Model** above Test case. The registry supplies compatible choices;
verified installed models with a successful smoke record are enabled. Quick
offers MoGe-2, MapAnything, DA3 Small/Base/Large and Pi3X; Multi excludes MoGe-2.
Omega remains disabled with its existing access blocker. These are pretrained
adapters already integrated under LAB-001, with no new architecture/dependency.

MoGe-2 Quick and MapAnything Multi retain their original pipeline/profile and
`/api/jobs` contract. Other choices use `POST /api/demo/jobs`: inputs become a
versioned Lab dataset; the existing sequential worker runs the selected model
at long edge280, its registry precision, confidence0 and target20k faces. No OOM
fallback or model substitution. The Lab accepts an explicit subset of3 as well
as existing sizes, preserving the 2–4-view main-page contract. Three-view main
inference has not been measured. Use `/lab` for advanced settings/benchmarks.

`/api/demo/runs` merges baseline history with completed main-page Lab experiments,
newest first; `/api/demo/runs/{id}` adapts real raw/refined GLB/PLY, per-view RGB/
depth PNG, metrics, poses, numeric NPZ and ZIP into the main viewer. Lab totals
exclude queue/import/ZIP and are labeled separately from baseline totals. These
profiles/timing scopes must not be presented as a controlled model ranking.
DA3 keeps relative scale; room dimensions remain null. Missing surface detection
is shown as N/A. Raw room.json is never translated or filled with guessed data.

The **English / Tiếng Việt** button in the top-right header switches the main
page labels, hints and dynamic status without rerunning inference or changing
camera/model/input selection. Its preference survives reload in localStorage.
Source filenames, scientific model identifiers and raw JSON remain source data;
the separate advanced `/lab` page retains its existing localization.

Actual GPU/export checks (fresh report path required):

```powershell
.\.venv-moge2\Scripts\python.exe scripts/test_demo_models_e2e.py --model pi3x --mode quick --report artifacts/demo-model-language/new-e2e.json
```

Evidence: research/experiments/demo-002/validation.json and
docs/handoffs/DEMO-002-windows-01.md.

## Original baseline verification

```powershell
.\.venv-moge2\Scripts\python.exe -m unittest discover -s tests -v
python scripts/test_visual_demo_e2e.py --url http://127.0.0.1:8765
```

The live E2E uses the actual official photo, preserves original upload bytes,
executes CUDA inference, rejects concurrent GPU generation, downloads actual
PNG/NPY/PLY/GLB files, verifies null dimensions and checks downloaded ZIP CRC/
file hashes. It does not simulate a prediction or replace the model.
API tests validate input/path/origin boundaries and interrupted/missing-weight
failures. API/asyncio checks need working loopback sockets; on this Windows
machine the sandbox blocked socketpair initialization, so those checks run
outside it. A supported Windows browser is additionally used to verify WebGL,
all three render modes, camera controls, real UI generation and export behavior.
See the VISUAL-001 handoff for actual outcomes rather than assuming this checklist
has passed. No mobile deployment, decoration or generative feature is included.
