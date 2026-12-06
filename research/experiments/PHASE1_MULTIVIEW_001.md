# Phase 1 real indoor pilot and MapAnything multi-view — 2026-12-06

Status: real inference/export/API/browser execution completed on Windows.
This is a feasibility pilot, not an accuracy benchmark. No ground-truth room
dimensions, mesh or camera trajectory was used. All accuracy fields remain null.

## Inputs, source and hardware

Four genuine indoor cases: MoGe's official HouseIndoor, Office and Restaurant
photographs, plus the two office photographs in MapAnything's official Desk demo.
Immutable input hashes/source URLs are under manifests/phase1-indoor-cases.json
and official-desk-case.json. Owner captures can be added later; none was required
or fabricated. Individual photo rights are not assumed from model licenses.
An Open3D Redwood livingroom sample was inspected, identified as synthetic and
excluded from this real-world evaluation. No synthetic replacement is displayed.

RTX 4060 Laptop 8,188 MiB, i9-14900HX, Windows 11, CPython 3.12.10,
torch 2.7.1+cu128. MapAnything uses isolated NumPy 2.1.3/UniCeption 0.1.7;
MoGe keeps its original environment. Both pip checks pass. Complete Windows
locks and official source/checkpoint/encoder revisions are committed.

MapAnything is the smaller official **Apache V1** checkpoint, not the latest
giant release. Its 2,253,444,224-byte safetensors SHA-256 matches the official
artifact. Two views at long edge 518, bf16 AMP, memory-efficient inference and
minibatch 1 succeeded without CUDA OOM. The automatic 280 retry was therefore
not exercised. Three/four-image VRAM feasibility is not established by this pilot.

## Matched Desk case comparison

The upload E2E preserved the exact original photo bytes and saved both images
as case `4f56010649934ed8af3abdb329eaac1c`. Quick Scan uses its first photo;
Multi-View uses both. JSON evidence: phase1-multiview-001/upload-e2e.json.

| Measured quantity | MoGe-2 Quick Scan | MapAnything Apache V1 |
| --- | ---: | ---: |
| Images / image long edge | 1 / 768 | 2 / 518 |
| Inference seconds | 1.076596 | 1.663934 |
| Worker total seconds, including ZIP | 8.587577 | 26.004281 |
| Peak PyTorch allocated bytes | 1,188,314,112 | 3,741,598,720 |
| Accepted points, overlap may duplicate | 437,300 | 373,002 |
| Full mesh triangles | 209,168 | 176,850 |
| Full GLB bytes | 4,240,164 | 3,609,748 |
| Simplified triangles | 19,999 | 19,999 |
| Simplified GLB bytes | 415,020 | 418,024 |
| Point cloud PLY bytes | 6,997,043 | 5,968,275 |
| Downloaded ZIP bytes | 19,451,155 | 27,807,319 |
| Evaluated metric accuracy / room coverage | Unknown | Unknown |

Totals include process-side imports, checkpoint initialization/verification,
geometry, partial room and export preparation; queue/upload and HTTP polling are
excluded. Model loading and filesystem cache effects are substantial. Inference
timers have adapter-specific postprocessing/transfer scope, recorded in JSON.
GPU allocator peaks exclude desktop/driver and other processes. Different
resolution/view budgets prevent interpreting point/triangle counts as quality.
These are individual executions under current laptop load, not statistical rankings.

Additional real MapAnything runs: official case job aab1e7a0e81d4fbfa445d415e17c8fbd
had 1.765304 s inference / 26.901509 s worker total; browser-generated job
1aed3d188898423b9d65ba10aeb44a53 had 1.554 s / 19.820 s (rounded).
Both used 3,741,598,720 peak allocated bytes; the first reserved 4,146,069,504 bytes.
They exported the same geometry counts. Same-GPU array equality checks are
recorded separately in repeatability.json; this does not establish cross-device
or cross-version reproducibility.

## Multiple single-view cases and observed quality

| Case | Inference s | Worker total s | Points | Triangles | Full GLB bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| HouseIndoor | 1.223440 | 8.726241 | 390,952 | 189,916 | 3,837,344 |
| Office | 1.046185 | 7.888479 | 377,887 | 180,608 | 3,675,388 |
| Restaurant | 0.953532 | 7.925112 | 383,426 | 163,804 | 3,412,016 |
| Desk, first photo | 1.043331 | 8.534020 | 437,300 | 209,168 | 4,240,164 |

All four completed real GPU inference and reloadable GLB/PLY/depth exports;
downloaded ZIP CRC/file SHA checks passed. Successful export does not imply
complete/correct reconstruction. Direct interactive inspection showed:

- HouseIndoor retains visible surface estimates from the preserved baseline;
  missing room boundaries and floor/ceiling evidence prevent full dimensions.
- Office has recognizable table, shelving and wall regions; furniture edges and
  intervening areas contain holes and fragmented surfaces.
- Restaurant preserves recognizable table/chair regions but leaves large gaps,
  disconnected thin fragments and little complete enclosing room structure.
- Single-view Desk shows the orange wall/window/desk arrangement with missing
  window and occluded furniture regions. Multi-view additionally represents the
  red-wall side from the second photograph, while furniture/floor regions remain
  sparse, disconnected and incomplete. The joint export is not visually a finished
  room; this experiment does not demonstrate an overall geometry-quality win.

MapAnything estimates both camera poses; these are not measured camera positions.
The exported cloud uses a rigid first-camera gauge with no scale change. Meshes
concatenate observed per-view grids, so overlap duplicates, seams and inconsistent
depth are possible. There is no TSDF fusion, loop closure or hidden-wall completion.

The first multi-view run reports 176,421 occupied 2 cm voxels at **predicted** scale
and 184,225/188,777 accepted pixels per view. These are support proxies, affected
by scale, quantization and resolution; they are not a room coverage percentage.
Model-ray vs estimated-pinhole median residuals are ~1.85/1.73 pixels in that run;
those are self-consistency diagnostics, not ground-truth reconstruction error.

## Failures, verification and room-structure implications

Three real integration failures are preserved in integration-failures.json:
project `scripts` package name collision; an upstream Torch Hub network call;
and safetensors shared parameter aliases missing from a naive state-dict load.
Fixes: explicit local package, pinned official DINOv2 code in Torch Hub local mode,
and the same strict shared-alias-aware safetensors loader used by the official
HF mixin. No required tensor was silently ignored and no random fallback was used.
No real CUDA OOM occurred. No selected real photo caused an inference failure
after those integration fixes; difficult geometry remains visible as described.

`verify_multiview.py` passed both completed API runs and the browser run: proper
rotation matrices, first-camera identity, per-view-to-fused transform equality,
pixel/normalized intrinsic conversion, camera-Z depth, exact point counts,
GLB reload/counts and room JSON Schema. The first full output directory is
33,969,497 bytes; ZIP size is reported separately because it compresses and adds LOD.

Browser evidence: real Generate in both scan modes, actual WebGL full/LOD/PLY
render counts, orbit/zoom/pan/reset, view-2 RGB/depth and camera-pose download.
The downloaded camera_poses.json SHA matches the generated artifact. All source
images/depths and geometry are actual pipeline outputs. An initial page-load
selection race and stale input label were corrected during UI QA.

The multi-view room fit found two **unclassified** plane candidates without gravity.
All width/depth/height fields are null. More view support can inform plane merging,
but these data do not establish semantic wall/floor/ceiling labels, calibrated
dimensions or closed boundaries. docs/MULTIVIEW.md records the next research:
view-indexed plane support/residuals, pose agreement, verified gravity/reference
scale and observed boundary constraints before editable parametric reconstruction.

No mobile/Unity deployment, training, accuracy leaderboard or external artifact
publication was performed. Binary images/weights/results remain local and ignored.
