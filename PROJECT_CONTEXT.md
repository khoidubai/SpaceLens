# Project context

PHASE1C-008 supersedes007 research-only UI state:owner requests direct use of
tested models.1C now exposes experimental ObjectClear/SDXL removers and separate
SmolVLM/Qwen2B/Qwen4B background choices. Qwen2B UI default,legacy SmolVLM API
default retained. SD removal default unchanged. Prompt autofill stays editable;
ObjectClear has fixed removal text so suggestions/text are disabled for that
selection. FLUX remains visibly401 blocked. Reuses existing verified models/envs;
1A/1B preserved. See ADR-0022 and docs/PHASE1C.md for current interfaces.

- Latest1C execution (PHASE1C-003,owner authorized):LaMa and PowerPaint v2.1
  both ran on RTX4060 Laptop8GB in independent environments,on identical real
  images/masks20px,plus SD reference. Measured peaks0.3203–0.3628GiB LaMa and
  4.4038–4.4505GiB PowerPaint;no OOM.1C now has a model selector with SD default
  and experimental LaMa enabled. PowerPaint is disabled pending quality review:
  its Desk result invents object-like contents. LaMa also has texture artifacts.
  Owner image payloads remain local;no ground-truth accuracy.1A/1B unchanged.
  See PHASE1C_003.md,ADR-0019 and latest handoff. This supersedes the earlier
  survey-only/pause statements for these two explicitly authorized pilots.

- Latest1C survey (PHASE1C-002):owner reports20px mask expansion improves their
  result. Proposed new comparisons:LaMa and PowerPaint v2-1 first,ObjectClear
  conditionally for higher-memory SDXL/effect removal. Pins/HEAD checks recorded;
  no new candidate executed or app changed. Await owner pilot acceptance.

- Latest owner instruction authorizes1C:separate single-image instance segmentation
  and selected-object2D inpainting,without3D. Implemented at `/phase1c`,reusing
  existing isolated pretrained runtime.29Desk proposals and actual single/multiple
  removal tested. Useful small-picture result;TV removal fails visually.1A/1B
  behavior preserved;only1A navigation adds1C. See docs/PHASE1C.md and handoff.

- Owner paused further development/model experiments on14December2026. Current
  deliverable is a results/visual-asset handoff for another AI to author10–12slides;
  see PRESENTATION-002. Await subsequent instruction before resuming coding.

- Subsequent instruction authorizes PHASE1A-002 manual furniture tools only;
  implemented20procedural types,drag/drop,editing/color/delete,JSON/GLB and
  independent demo draft. Model experiments remain paused. Optional `furniture`
  array extends the manual1A contract;old room JSON remains supported.

- Name: **SpaceLens — Low-Cost Mobile-Based 3D Room Reconstruction and Interactive
  Interior Design**.
- Phase: Phase1A manual editor implemented. The separate proposal/review helper
  exists, but does not satisfy the owner's corrected Phase1B target: furnished
  room photos -> reconstruction -> furniture removal -> empty architectural3D
  room (ADR-0012, 2026-12-14). Corrected1B is not implemented.
- Previous scoped survey: PHASE1B-002 completed source/weight access audit and
  integration proposal (ADR-0013). Owner requires automatic completed/textured
  empty3D output, not only a simple-material shell. No inspected complete stack
  is verified on this8GB GPU; no new model inference or installation occurred.
  See research/survey/PHASE1B_PRETRAINED.md and its pinned metadata audit.
- Superseding execution state, PHASE1B-003: owner approved core stack; separate
  `.venv-defurnish` and six actual sequential GPU pilots now exist. Recorded
  full-profile peak allocated<=3.2436GiB; memory fits, but generated room quality
  failed. No conditional1B integration/app change;1A remains intact. Corrected1B
  is still unfinished. See research/experiments/PHASE1B_003.md,ADR-0014 and handoff.
- Latest execution, PHASE1B-004: owner-approved isolated MVInpainter-F256 native
  compatibility port ran2/4/8 genuine views on RTX4060 Laptop8GB. Peak allocated
  3.9259/4.3716/5.2610GiB; no OOM. Author-sample shoe removal is promising across
  views; difficult Desk furniture removal/consistency improvements are mixed.
  First edited view is held fixed, not ground truth. Actual comparison images,
  timings, failure records and appearance-only reused-geometry GLBs exist.
  See PHASE1B_004.md, phase1b-004/validation.json and ADR-0015. No app/1A/1B changes.
  Prototype gains are useful evidence; complete empty-room reconstruction remains
  unfinished. Next: cleaner anchors/masks and controlled overlapping captures.
- Goal: research a mobile capture, 3D reconstruction and interactive interior
  design workflow, with reproducible evaluation and a usable mobile client.
- Windows responsibilities: GPU computing, training, computer vision,
  reconstruction, AI backend, Android Emulator.
- macOS responsibilities: Unity viewer/mobile development, Xcode/iOS builds, deployment and
  testing on iPhone 16 Pro Max. Hardware/API capabilities must be verified.
- Collaboration: two Codex agents, independent local clones, one private GitHub
  repository. No dependency on either machine's conversation history.
- Shared truth: these root memory files, handoff records, ADRs, Git history and
  versioned artifact manifests. Remote work is shared only after a successful push.

## Current infrastructure contract

Monorepo with isolated mobile/API/ML/research areas. Python 3.12 is only the
standard-library infrastructure baseline, not a commitment for future ML
runtimes. Infrastructure checks use only standard library; geometry/room tests
use their own pinned CPU dependencies. The owner authorized a local FastAPI and
Three.js research demo; no production storage vendor has been chosen.
Phase 1 uses pretrained MoGe-2 with an isolated Windows PyTorch
runtime, PLY/GLB exports and room.schema.json 1.0.0; the owner names
Unity as the future viewer. See configs/moge2.json for immutable source/weight
references and research/survey/PHASE1_MODELS.md for the scoped comparison.

The owner additionally authorized real MapAnything multi-view inference, isolated
dependencies, case/run management and measured comparisons. Current task branch
is `feat/windows/phase1-multiview`, based on visual-demo checkpoint `cb2da93`.
MoGe baseline source/weights/locks remain preserved. MapAnything Apache V1 is the
smaller official checkpoint selected for the 8 GB feasibility profile; it is not
the latest giant checkpoint. See configs/mapanything.json for exact revisions.
Multi-view execution succeeded on two official Desk photographs at long edge
518: three real GPU runs, 373,002 points, 176,850 full triangles, 19,999 LOD faces,
3,741,598,720-byte peak allocated GPU memory, actual camera poses/depth/GLB/PLY.
Full GLB is 3,609,748 bytes; LOD 418,024 bytes. No CUDA OOM occurred. Three/four
views are accepted by the bounded profile but VRAM support is not yet measured.
Four genuine indoor cases ran through MoGe; real uploads, both model modes,
browser controls and downloads passed. Official paired Desk photographs are local;
owner photographs will be provided later. Mobile/Unity deployment stays deferred.

Config precedence: committed base TOML -> committed OS example -> ignored
`configs/local/<profile>.toml` -> supported `SPACELENS_*` environment overrides.
Only infrastructure scripts use the provided config loader. `.env` is a manual
template, not automatically loaded. Future services must implement and document
their own explicit loading behavior.

## Current external state

- Initial infrastructure main commit is `bc55a57`; remote main was fetched.
- Origin: `https://github.com/khoidubai/SpaceLens.git`.
- Current handoff branch: `feat/windows/phase1-multiview`, published and verified
  at source checkpoint `c4680443d0c01edd8483852d1bd4660ab91f44f0`; final result/UI/
  context commits follow on this branch. Original MoGe branch remains available
  at b7d8826. Main is unchanged. Fetch the final branch tip before continuing.
- Remote branch rules and CI results have not been inspected.
- Pinned official MoGe-2 ViT-S Normal weights and official sample are local,
  ignored and checksummed; no private capture or dataset was acquired. External
  artifact store/tracker is still unconfigured.
- GPU inference and Windows tests were executed successfully. macOS/Xcode,
  iPhone, Android and cross-hardware repeatability have not been tested.
- Local demo is running at http://127.0.0.1:8765/ with Quick Scan / Multi-View
  modes, local case/run history and measured comparison/export. Restart after a
  reboot with .venv-moge2's scripts/serve_visual_demo.py. All output payloads are
  ignored/local; small experiment evidence is in research/experiments/phase1-multiview-001.
- Baseline: 390,952 points; full mesh 189,916 triangles / 3,837,344-byte GLB;
  simplified mesh 19,999 triangles / 411,180-byte GLB. Scale is learned and
  uncalibrated. RANSAC found only two wall candidates; room dimensions are null.
- Local ZIP: `artifacts/spacelens-phase1-viewer.zip` (917,711 bytes), containing
  the simplified mesh and metadata, with hashes in the tracked experiment index.
  It has not been uploaded; a private transfer is still required for macOS.

## Boundaries and next milestone

The scoped five-model review is in research/survey/PHASE1_MODELS.md. Broader
`SURVEY-001` must still compare
capture capabilities, reconstruction approaches, mobile/backend options,
compute/memory/latency budgets, privacy, licensing and reproducible evaluation.
The owner accepts later system proposals before implementation beyond the
explicitly authorized Phase 1 scope. Next evidence: overlapping views, orientation
and a measured reference; next integration validation is macOS geometry/import.
Keep room captures private. Any room imagery sharing needs consent and a defined
retention/access policy. Do not invent benchmark results or research conclusions.
Latest evidence/report: research/experiments/PHASE1_MULTIVIEW_001.md and
docs/handoffs/MULTIVIEW-001-windows-02.md. Joint pose-estimated support remains
partial: two unclassified planes, unknown dimensions, learned uncalibrated scale.

## LAB-001 superseding current task context — 2026-12-07 Asia/Taipei

The owner authorized the advanced reconstruction/benchmark laboratory. Current
branch is `feat/windows/reconstruction-lab`, base `9539cedfe42652ef29baa3e9ec451a0fa1bb13f2`.
Earlier multi-view branch/result paragraphs are historical baseline evidence.
The new local page `/lab` extends the same FastAPI service; the original `/` and
both baseline environments/pins stay available. See ADR-0008, docs/LABORATORY.md,
research/survey/LAB_MODELS.md and docs/handoffs/LAB-001-windows-01.md.

Six models executed real inference: MoGe-2, MapAnything Apache V1, DA3 Small/Base/
Large, Pi3X. New DA3/Pi3X runtimes are isolated. All six completed a 52-run official
Desk pilot (13 warmups, 39 measured reconstructions) with raw/refined/TSDF outputs.
Omega checkpoint download actually returned 401 GatedRepo; optional LoopVGGT
rejected the available MapAnything fusion layout. Both remain visibly disabled.
No ground-truth dataset, owner captures or quantitative accuracy is available.
Relative DA3 scale cannot be called calibrated meters; missing room dimensions
stay null. Hardware support is measured only for the recorded profiles.

Registry: configs/models.json. Versioned datasets: ignored data/lab/datasets.
Durable experiment index: artifacts/lab/experiments-index.json. Outputs default
artifacts/benchmarks, with explicit allowed subdirectories. Sequential GPU worker
processes and a shared cross-process lease prevent baseline/lab overlap. Actual
OOM/cancel/retry/load-unload checks passed, including zero allocated/reserved
PyTorch memory after unload. GPU board power includes desktop/background use.
Model binaries and dataset images are local, not published to Git. The Mac agent
must transfer checksummed artifacts through ARTIFACT-001 before importing them;
Windows CUDA locks have not been validated for macOS.

Final LAB-001 validation: second 52-run pilot from clean published source 2be8323
passed all39 measured 3D/export checks. Additional actual browser DA3 runs,
12charts, history/reload, dataset revisions and baseline Quick/Multi live
regressions passed. 43 CPU/API tests PASS. Evidence: research/experiments/LAB_001.md
and lab-001/*.json. Task complete within owner acceptance allowing verified
model blockers; optional LAB-002 remains blocked. Fetch latest task branch tip
for final UI fixes and handoff; never use an earlier local conversation as state.

## PRESENTATION-001 — 2026-12-07 Asia/Taipei

Completed a15-slide English research progress presentation for Prof. Prasan Kumar
Sahoo, student NGUYEN TRAN NGUYEN KHOI. Files: docs/presentation/progress-report/
(PPTX,15-page PDF, speaker notes, actual application screenshots and figures).
Microsoft PowerPoint automation duplicated the original ABC template slides;
source POTX SHA unchanged, master/3layouts/media preserved. Actual clean-source
LAB-001 metrics and visible geometry screenshots only; accuracy/dimensions remain
unavailable. All15 slides rendered and individually inspected, no text overflow
candidates. Reconstruction source/environments unchanged. See presentation README
and docs/handoffs/PRESENTATION-001-windows-01.md. Branch docs/windows/progress-presentation.

## DEMO-002 — Main-page model selection and English/Vietnamese

The owner requested model selection directly on `/` and a top-corner EN/VI
toggle. Branch feat/windows/demo-model-language, base0001d61. The registry now
filters compatible executed models for Quick/Multi; original MoGe Quick and
MapAnything Multi API/worker profiles remain intact. Other selections call
`/api/demo/jobs` and reuse the existing isolated Lab worker, returning actual
outputs through `/api/demo/runs/{id}` to the main viewer/history. The fixed main
Lab profile is280px, registry precision, confidence0, target20k; `/lab` retains
advanced controls. No checkpoint/environment change or fabricated geometry.

Main-page localization is client-side, persisted locally, and excludes raw
JSON. Real DA3 Base two-view button generation and Pi3X one-view API/export
passed; original MoGe/MapAnything upload-to-export regression passed. 44 tests
PASS. See DEMO-002-windows-01.md and research/experiments/demo-002/validation.json.

## PHASE1A-001 — Current phase, 2026-12-13 Asia/Taipei

Owner explicitly approved the revised phase split and Three.js implementation.
Main `/` (alias `/room-editor`) now provides manual rectangular room dimensions,
door/window openings, column CRUD, 3D selection/orbit/zoom/pan/presets/cutaway,
Undo/Redo, JSON import/download, GLB export and browser draft persistence.
Dimensions are interior meters, origin front-left floor,+Y up,+X right,+Z back.
All structure is user-defined, not photo-derived or calibrated. Optional local
reference images retain hashes/metadata only in saved JSON; pixels require
reattachment after reload. EN/VI is preserved.

New contract: packages/contracts/parametric-room.schema.json,
`spacelens.parametric-room/1.0`, deliberately separate from the existing observed
partial-room schema. JSON is editable source; GLB is derived complete manual
geometry, independent of viewer cutaway. Invalid out-of-bounds/overlapping edits
are rejected without changing the applied document. See docs/PHASE1A.md.

Original demo moved to `/reconstruction`; Lab and original APIs/ML pipelines/
weights/environments are unchanged. The new editor is CPU/browser-driven and
does not invoke inference. Optional launcher `--data-root` supports an isolated
source worktree reusing local runtimes/data; prepared static assets remain in
the source worktree. Never run two inference servers against the same data root.

Branch feat/windows/phase1a-room-editor, base da8bc5d; isolated worktree preserves
owner's existing PPTX edits. 45 CPU/API and8 Node contract tests PASS; actual
browser CRUD/selection/camera/persistence/reference/import/export checks PASS.
Final exported five-component fixture has verified openings on all four walls,
floor/ceiling/column dimensions and manual metadata. No new photo-derived
accuracy or inference performance claim. Handoff PHASE1A-001-windows-01.md and
research/experiments/phase1a-001/validation.json are the resume source.

## PHASE1B-001 — Separate proposal/review workflow, 2026-12-13

Historical implementation record; superseded as the intended1B scope by
ADR-0012. Functional tests below do not validate furniture removal or empty-room
reconstruction. See docs/PHASE1B.md for the corrected target and missing modules.

Owner requested a separate1B tab while preserving manual1A for side-by-side
professor review. `/phase1b` now uploads1–4 images and delegates to original
MoGe-2(single)/MapAnything(multi) profiles, displays actual geometry/depth and
inferred outlines, saves immutable plane-evidence proposals and explicit user
reviews. Original `/`, `/room-editor`, raw demo and Lab remain available.

Source plane semantics/scale are unverified. Complete dimensions/thickness stay
null/blank; no bbox or duplicate fragment is promoted to room size. User-assigned
opposing planes can offer an unverified near-parallel separation with explicit
scale acceptance; relative-scale history never supplies meters. Doors/windows/
columns are unsupported automatic outputs and remain manual1A tasks. See
docs/PHASE1B.md and packages/contracts/room-proposal.schema.json.

Review creates a user-approved rectangular parametric document with original
evidence and per-field decisions in `reconstruction_proposal`. The editor URL
contains review ID; its local draft key differs from the manual key. Original1A
tab/session and persisted JSON were verified unchanged. New editor dimension
changes record overrides while retaining original decisions. JSON/GLB preserve
the audit. Raw-to-parametric spatial alignment remains explicitly not established.

Branch feat/windows/phase1b-room-proposals, base a1ee823, existing isolated source
worktree. Four actual GPU runs(2API+2browser) and reviewed-room export passed;
52 Python/10 Node tests PASS. Two comparison tabs and local service8765 retained.
No environment/checkpoint/ML-worker change. Handoff PHASE1B-001-windows-01.md and
research/experiments/phase1b-001/validation.json contain exact evidence/resume steps.

1C now supports optional English background text for SD-ControlNet only. User description is a desired fill hypothesis,not observed hidden geometry. LaMa has no text conditioning;PowerPaint remains held. No VLM installed. See PHASE1C-004 handoff.

PHASE1C-005 supersedes no-VLM state:optional local SmolVLM-256M uses surrounding context crop and three short VQA questions. Conservative draft filtering and explicit user adoption before SD. Actual512/BF16 GPU trial peak0.6521GiB. Weak floor/lighting answers mean experimental use only;no hidden-background truth or accuracy gain. Runtime dependencies and1A/1B unchanged.

PHASE1C-006:owner requests actionable empty-room prompts and automatic filling. Fixed empty-room intent is composed with filtered VLM observations;this template is explicit in metrics,not presented as new VLM reasoning. New suggestion automatically fills editable field;no Use button. Selection changes clear untouched automatic draft,manual edits retained. SD custom prompt is placed first to avoid burying intent after default text. Masks and1A/1B unchanged;Select all still required for all detected objects. No new model or quality claim.

PHASE1C-007 actual trial:Qwen3-VL2B BF16/SDPA,Qwen3-VL4B Q4_K_M+Q8 projector via verified llama.cpp Vulkan,and SDXL/ObjectClear FP16 CPU-offload executed sequentially on RTX4060 Laptop8GB.15attempts,12completed,3retained failures;FLUX401 access-blocked,not run. Existing isolated defurnishing environment reused unchanged. ObjectClear requires explicit local compatibility copy using execution-device instead of offloaded UNet device and resident CUDA VAE;official source/weights remain pristine. Both inpainting candidates fit memory but still leave/generate objects. VLM descriptions need review and do not establish hidden-background truth. New candidates remain research-only;1A/1B/1C UI and defaults untouched. See PHASE1C_007.md,portable validation.json and local artifacts/phase1c007/report.html. No binary sync/store configured.
