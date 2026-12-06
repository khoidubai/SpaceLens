# Phase 1 multi-view research workflow

This extends the existing MoGe-2 pipeline and local viewer. It does not initialize
another application. Quick Scan retains the pinned MoGe-2 baseline; Multi-View
Scan runs the official MapAnything adapter in `.venv-mapanything`, independently
of `.venv-moge2`. Execution evidence belongs in the experiment report and handoff.

## Official source, checkpoint and feasibility profile

- Source: https://github.com/facebookresearch/map-anything, Apache-2.0, revision
  `3d10cf7a3016fc0f9bb13a071ee66c47b10be0d9`.
- Checkpoint: https://huggingface.co/facebook/map-anything-apache-v1, Apache-2.0,
  revision `59bcb2c461d5439939f91e5608877db5c58363eb`, 2,253,444,224-byte
  safetensors. SHA-256 is in configs/mapanything.json and verified before inference.
- The latest https://huggingface.co/facebook/map-anything-apache checkpoint is
  larger (4,914,062,480-byte safetensors). V1 is deliberately labeled; results
  cannot be presented as measurements of the latest giant release.
- Supported low-memory inference: `memory_efficient_inference=True`, minibatch 1,
  bf16 AMP, 2–4 genuine same-scene RGB images, long edge 518. CUDA OOM retries
  the same images at long edge 280 and records both attempts. No image is silently
  dropped. This bounded app profile does not claim all larger sets fit in 8 GB.
- Local loading uses pinned official DINOv2 code at revision
  `7764ea0f912e53c92e82eb78a2a1631e92725fc8` and strict safetensors state keys.
  UniCeption calls torch.hub even with pretrained=False; the adapter temporarily
  redirects only its exact DINOv2 constructor to torch.hub's local source mode.
  This changes code lookup, not architecture or checkpoint tensors. Unexpected
  model/network requests fail. No redundant DINO weights are fetched at inference.
- Dependencies: CPython 3.12 / torch 2.7.1 CUDA 12.8, isolated NumPy 2.1.3 because
  official rerun-sdk 0.24.1 requires NumPy >=2. MoGe keeps its NumPy 1.x runtime.
  Install the complete Windows lock after validated preparation; no lock is
  implied for macOS/CUDA support there.

## Preparation and launch on Windows

```powershell
py -3.12 -m venv .venv-mapanything
.\.venv-mapanything\Scripts\python.exe -m pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu128
.\.venv-mapanything\Scripts\python.exe -m pip install -r environments/windows/mapanything/requirements.lock
git clone https://github.com/facebookresearch/map-anything.git .cache/vendor/map-anything
git -C .cache/vendor/map-anything checkout --detach 3d10cf7a3016fc0f9bb13a071ee66c47b10be0d9
git clone https://github.com/facebookresearch/dinov2.git .cache/vendor/dinov2
git -C .cache/vendor/dinov2 checkout --detach 7764ea0f912e53c92e82eb78a2a1631e92725fc8
python scripts/prepare_mapanything.py
.\.venv-mapanything\Scripts\python.exe -m pip check
.\.venv-moge2\Scripts\python.exe scripts/serve_visual_demo.py
```

Use existing directories/environments when already prepared; do not clone over
them. Weights/images/vendor sources/venvs remain ignored. The prepare script
checks hashes and resumes partial Windows downloads. HTTP download interruptions
can be retried; never rename an unverified partial checkpoint manually.

Open http://127.0.0.1:8765/. Select Quick Scan or Multi-View Scan, a saved case or
up to four JPEG/PNG uploads. Confirm the multi-view images show the same room.
Save a named case to reuse inputs across methods. Quick Scan uses the first view
of a selected multi-image case; Multi-View uses all its views. Generate executes
one GPU worker at a time. Results/history include failed and interrupted runs.

```powershell
.\.venv-mapanything\Scripts\python.exe scripts/reconstruct_multiview.py --images data/test-cases/official-desk/inputs/view-00.jpg data/test-cases/official-desk/inputs/view-01.jpg --output artifacts/mapanything-desk-new
.\.venv-moge2\Scripts\python.exe scripts/run_demo_cases.py --cases official-desk --modes quick multi --report artifacts/experiments/desk-new.json
```

Every CLI output/report path must be fresh. Raw inputs, per-view predictions,
metadata, camera poses, metrics and exports remain separate in each job folder.
CLI failures preserve failure.json; app failures preserve job.json/worker.log.
These logs describe actual execution, not an accuracy judgment.

## Geometry and room contract

Official camera poses are camera-to-world in OpenCV coordinates. A rigid transform
`inverse(T0) @ Ti` expresses all views in the first predicted camera frame. Original
model poses are also retained; scale is never changed. Raw PLY and fused points
use right/down/forward; GLB uses diag(1,-1,-1). Pixel intrinsics are explicitly
converted to the existing half-pixel normalized convention before common geometry
processing. Camera/depth files for every view remain individually exportable.

The mesh concatenates continuous observed per-view surfaces. It can contain
overlap duplicates, seams, inconsistent surfaces and gaps; it is not watertight
TSDF fusion or editable parametric architecture. LOD is an approximation from the
same predictions, not a second inference or generated missing structure.

Room plane fitting uses all accepted transformed points. Without gravity evidence,
planes remain unclassified. Optional upright is an explicit unverified assumption.
Plane envelopes and intersection candidates are inferred geometry. Width, depth
and height remain null when boundaries/calibration are not supported. Multi-view
alone does not justify inventing obscured walls or room dimensions.

Next parametric research: evaluate per-view plane agreement after estimated pose
alignment, merge only compatible supported planes, retain view IDs/residuals,
obtain gravity and a measured scale reference, then test floor/wall/ceiling labels
and visible boundary constraints. Keep unsupported closures separate from observed
surface evidence. This is a research plan, not a claim that it is implemented.

## Comparing experiments

Compare matched case IDs, input hashes, views and resolution. Inference includes
the official API's geometry postprocessing and output transfer; total includes
checkpoint loading/verification, export and partial room work as specified in each
report. PyTorch allocated/reserved peaks exclude driver, desktop and other apps.
One cold run under current load is not a stable benchmark distribution.

Point counts and predicted-scale 2 cm union voxel counts are support proxies.
They do not measure ground-truth reconstruction coverage or geometry accuracy;
overlap duplication, learned scale and resolution affect them. Record qualitative
holes, outliers, thin surfaces, reflective windows and pose seams separately.
No accuracy or dimensional error is published without ground-truth evaluation.

Official paired photos have pinned provenance in manifests/official-desk-case.json.
Their individual photograph license is not separately stated; do not redistribute
the images or assume the model license grants dataset rights. Owner images can
be added later through the same upload/case workflow, with measured reference and
capture consent. No owner capture is required to finish the official-sample demo.
