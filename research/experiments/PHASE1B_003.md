# PHASE1B-003 — Actual RTX4060 pretrained defurnishing pilot

Date: 2026-12-14, Asia/Taipei. **Memory feasibility PASS; empty-room quality FAIL.**
The conditional1B integration gate was not met. No app/1A/1B code was changed,
no new generate button was enabled and the existing localhost service was not
restarted. The corrected automatic empty-room milestone remains unfinished.

## What actually ran

New native Windows Python3.12.10 environment `.venv-defurnish`, separate from
MoGe,MapAnything and Lab runtimes. Exact declarations/lock:
environments/windows/defurnishing/. Torch2.7.1+cu128,Transformers4.57.3,
Diffusers0.35.2,Accelerate1.12.0. `pip check` passed. Pinned model files downloaded
and SHA256 verified, then inference ran offline/local only. SegFormer weights
use restricted PyTorch loading through Transformers; no remote custom code.

Executed models: SegFormer-B2 ADE20K,GroundingDINO-Tiny,SAM2.1-Hiera-Tiny,
SD1.5-inpainting plus one Canny ControlNet. All required pretrained tensors loaded;
strict loading diagnostics reject missing/unexpected/mismatched keys. A separate
SAM check confirmed empty diagnostics despite its video-model-type warning.

Two mask-only and four full pilots ran **sequentially under the shared GPU lease**.
Inputs reused actual completed MoGe/MapAnything outputs on three official scenes:
MoGe HouseIndoor,MoGe Office,and the genuine MapAnything paired Desk views.
No private capture, duplicate/cropped fake viewpoint or newly captured ground truth.
The Desk pair is partial scene coverage, not evidence of a complete room.

## Actual measured results

| Full pilot | Profile | Defurnishing worker time (s) | Peak PyTorch allocated (GiB) | GLB bytes | Quality gate |
| --- | --- | ---: | ---: | ---: | --- |
| house-full-001 | v1,25steps |18.875475 |3.2280 |3,897,360 | FAIL |
| house-full-002 | v2,40steps/seed73/guidance10/control1.5 |19.847204 |3.2280 |4,060,560 | FAIL |
| desk-full-001,2views | v1 |23.847807 |3.2436 |4,234,896 | FAIL |
| office-full-001 | v1 |17.936025 |3.2273 |4,156,868 | FAIL |

Times include worker imports/queue, checkpoint verification/loading, inference,
CPU completion/reprojection and geometry/image exports. **They exclude original
reconstruction and final ZIP writing.** They are individual functional runs,
not a controlled speed ranking or a measured fresh capture-to-export latency.
Source geometry was reused explicitly, not silently counted as new inference.

House v1 component measurements:

| Stage | Inference+postprocess (s) | Loading/hash verification (s) | Peak allocated (bytes) | Peak reserved (bytes) |
| --- | ---: | ---: | ---: | ---: |
| SegFormer |0.321651 |0.244096 |635,975,680 |1,157,627,904 |
| GroundingDINO |0.546569 |1.127978 |1,588,827,648 |1,879,048,192 |
| SAM2.1 |1.452779 |0.206594 |483,171,840 |679,477,248 |
| SD1.5+ControlNet |5.730928 |2.763992 |3,466,092,032 |3,695,181,824 |

Board sampling in that run peaked at4,630,511,616 bytes including desktop and
other processes; it is not isolated allocation. Sampler interval is0.5s plus
query overhead, so it can miss short peaks. No CUDA OOM occurred in these fixed
profiles. After workers exited, a read-only snapshot showed736MiB whole-GPU use
of8188MiB. Inside the first worker after model unloading,100,663,296 allocated
bytes remained; do not claim zero in-process memory. Process exit releases the
worker. No4-view or higher-resolution feasibility is established.

## What was implemented and why the gate failed

The experimental CLI reads immutable completed views/camera maps; semantic and
instance masks remove contents, depth-visible cross-view projection propagates
labels, and bounded fitted architectural planes hypothesize hidden support.
SD inpainting uses those projected architecture edges, retains exact original
pixels outside removal masks, and shares generated texture only where completed
depths agree. Exports separate preserved/inferred GLB nodes,PLY,per-view masks,
generatedRGB,completed depth,roomJSON,metrics and ZIP. Missing room dimensions
remain null; partial support never becomes calibrated/full-room geometry.

Direct inspection of all generated images found:

- House v1: a new blue chair/other object-like regions appear; floor and wall
  textures are distorted.77,269 removed pixels have no supported background.
- House v2: stronger generation settings still produce severe warping/residual
  objects;58,632 unsupported removed pixels remain. Seed also changes RANSAC
  sampling, so this is not an isolated guidance ablation.
- Desk: remaining chairs/contents, texture tears and inconsistent appearances
  between views. Unsupported removed pixels are2,289 and53,138 respectively.
- Office: residual/hallucinated furniture and strong background distortion;
  49,281 unsupported removed pixels remain.

These are qualitative failure observations and pixel-support counts, **not
accuracy metrics**. No aligned empty reference exists. Even where foreground
geometry is removed, plane extrapolation and appearance generation do not produce
a verified coherent whole room. Both generic inpainting and this prototype's
geometry guidance/completion need improvement; this does not prove the models
cannot work under every possible method/configuration.

All four actual GLBs/PLYs reload and ZIP CRCs pass. Independent checks confirmed
raw input artifact hashes unchanged, unmasked RGB bytes preserved, unsupported
removed geometry excluded, provenance masks consistent and dimensions null.
House output was also rendered from three point-cloud angles for inspection;
it remains partial/fragmented. Export validity is not a pass on room quality.

## Evidence, reproduction and next work

Tracked measured evidence and payload hashes:
[phase1b-003/validation.json](phase1b-003/validation.json). Model binary hashes and
exact revisions are included. Payloads live under ignored
`artifacts/phase1b/defurnish-pilots/<run-id>` in the original data checkout;
no binary/private room data was committed or uploaded. Artifact store unconfigured.

From this source branch, using the original checkout's separate interpreter:

```powershell
python -m venv "<data-root>/.venv-defurnish"
"<data-root>/.venv-defurnish/Scripts/python.exe" -m pip install -r environments/windows/defurnishing/requirements.lock
python scripts/prepare_defurnishing.py --data-root "<data-root>"
python scripts/prepare_defurnishing.py --data-root "<data-root>" --verify-only
"<data-root>/.venv-defurnish/Scripts/python.exe" scripts/run_defurnishing.py --data-root "<data-root>" --source "<completed-reconstruction-dir>" --source-run-id "<actual-run-id>" --output "<fresh-output-dir>"
```

In PowerShell prefix quoted interpreter paths with `&`. Use `--masks-only` for
segmentation or explicit `--config configs/defurnishing-pilot-v2.json` for v2.
Never overwrite a prior run or silently lower a profile after OOM. The prepare
script requires online download; actual inference is offline. No credentials/API.
Verify each actual output with `scripts/verify_defurnishing.py --source ...
--output ...`; optional `--overview` uses the existing baseline's Matplotlib,
not an undeclared dependency of the defurnishing runtime.

Next: reassess room-specific removal/completion or the surveyed learned multi-view
alternative before installing another architecture. A new method must pass real
raw/empty3D appearance/structure review, then implement and test1B integration.
Keep1A independent; no training/fine-tuning or additional architecture was run.
