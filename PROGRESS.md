# Progress

## Current state — 2026-12-14 (Asia/Taipei)

PHASE1C-008 supersedes007 research-only delivery:owner requests usable models.
ObjectClear/SDXL now callable from1C removal selector;separate SmolVLM/Qwen2B/
Qwen4B selector defaults to available Qwen2B. Prompt auto-fill/edit retained;
SD/SDXL accept text,ObjectClear fixed task disables text/suggestion controls.
Existing removal default remains SD;FLUX clearly disabled for401access.
Reusable verified XL/Qwen adapters preserve exact007 profiles/compat-v3 and
unchanged environments. Actual browser6GPU jobs completed:1segmentation,
3VLM jobs,2removals. SDXL46.8967s worker/27.8876s inference/5.3131GiB allocation;
ObjectClear45.7353s/20.7821s/5.7022GiB. Qwen4 final14.5953s worker/1.2632s
request/4.3174GiB sampled whole board,not allocation. Single observations,
no quality/speed ranking.70/70tests PASS;6artifact audits match masks/input and
preserve outside pixels. Browser prompt fill/edit,EN-VI,PNG/mask downloads PASS;
no console errors.1A/1B/baseline sources/envs unchanged. Server8765idle/ready;
native8877server exits after job. See PHASE1C-008-windows-01.md and phase1c-008
validation. Next:owner uses the experimental choices;FLUX still needs access.
Final repository guard329files,staged guard18files and whitespace checks PASS.

Latest PHASE1C-007 result:15actual attempts,12completed/3retained failures across
ObjectClear,SDXL,Qwen2B and Qwen4B. FLUX official access401 blocked,not run.
ObjectClear official-size688x512:20.5388s inference/45.3599s worker/5.6806GiB
Torch peak;SDXL1024x768:23.7729s/48.6259s/5.2914GiB. Both fit memory but still
generate/leave furniture and artifacts. Qwen2B v2:11.0547s/4.0387GiB allocated;
Qwen4B Q4 Vulkan:1.2883s request/4.7842GiB sampled whole-board. These memory/
timing scopes differ;no ranking or accuracy claim. Richer context still needs
review. ObjectClear initial device-placement failures preserved;explicit local
execution-device/resident-VAE compatibility copy works without vendor edits.
Official weights SHA verified. No dependencies,1A/1B/1C/UI/default changes.
Local side-by-side report and portable metrics;no binary upload. Status
ready_for_handoff,FLUX acceptance blocked on normal authorized access. See
research/experiments/PHASE1C_007.md and PHASE1C-007-windows-01.md for validation
and exact next steps. Earlier007 preparation notes below are historical.
Final checks:doctor/repo guard/script compilation PASS;68/68Python tests PASS
in existing demo environment,none skipped;15artifact-attempt audit PASS;
staged guard9files and whitespace PASS. No new browser E2E or FLUX run.

PHASE1C-003 executed LaMa and PowerPaint v2.1 in two new independent environments.
Six real matched runs: latest owner's working image/mask20 and public Desk TV,
each against SD-ControlNet,LaMa and PowerPaint. Owner case inference/worker/peak
allocated:LaMa0.340s/6.057s/0.3203GiB;PowerPaint19.869s/39.396s/4.4038GiB.
No OOM;strict pretrained restoration and identical frozen hashes verified.
One initial LaMa restricted-loading failure retained;real metadata allowlist
resolved it without unrestricted pickle or dummy classes. PowerPaint's learned
tokens,legacy position buffer and explicit CPU offload preserved. No training.
LaMa optionally enabled as experimental in1C;SD remains default. PowerPaint
memory fits but public TV result generates object-like contents,so quality
promotion held. LaMa removes TV but extends poster texture;no accuracy claim.
Browser actual upload/29proposals/LaMa20px removal/downloads/EN-VI PASS;2new
artifact checks preserve all outside-mask pixels.64Python/13Node tests PASS.
1A/1B sources/configs/environments unchanged;one loopback server on8765.
Private captures/results local only;portable hashes/metrics in phase1c-003.
See research/experiments/PHASE1C_003.md and PHASE1C-003-windows-01.md.
Next:owner reviews masks/results;PowerPaint remains held pending better evidence.

PHASE1C-002 survey completed after owner reports expansion20px helps. Current
1280->512resize means20working pixels become about8model pixels. Propose mask
brush/relative dilation,context ROI and bounded feathering as separate experiments.
Official source/weights/license/dependency audit:LaMa lightweight comparison,
PowerPaint v2-1 practical generative candidate,ObjectClear SDXL/effect removal
with higher8GB risk;BrushNet reserve,FLUX Fill deferred.4public pinned weight
HEAD200checks;metadata/source revisions saved in phase1c-002/source-audit.json.
No new install,weight payload,inference,UI change or service restart. No measured
candidate VRAM/quality claim. Next:owner acceptance of a fixed matched pilot.
See research/survey/PHASE1C_INPAINTING.md and PHASE1C-002-windows-01.md.

PHASE1C-001: separate `/phase1c` uploads one real photo,runs DINO+SAM2.1 instance
masks,selects by canvas/checkbox and sends selected union to actual SD-ControlNet
inpainting. All/clear,multi-select,mask expansion,result/mask exports,EN/VI and
use-result-as-new-input implemented. No3D;existing1A/1B remain independent.
8actual sequential GPU jobs completed;browser Desk segmentation29proposals,
9.460s worker/1.4004GiB peak allocated. Final2picture removal15.354s worker,
6.716s inference/3.1778GiB,PNG1,431,906bytes. Outside-mask pixels exactly preserved.
Small pictures removed with seams;TV recreates object-like forms in both profiles.
No exhaustive-recognition/accuracy claim.63Python tests +8artifact validations PASS;
actual browser upload/mask click/checkbox/multiple removal/download and EN/VI PASS.
Screenshot/raw results local;portable hashes in phase1c-001/validation.json.
Server restarted idle on8765 for routes;default historical model profiles/envs
preserved. Next:owner capture/mask feedback and targeted quality evaluation.
See docs/PHASE1C.md and PHASE1C-001-windows-01.md.

PHASE1A-002: owner resumed scoped manual editor work.20procedural furniture
types now support catalog drag/drop/click insertion,in-scene drag,numeric
position/elevation,size,rotation,color,delete,Undo/Redo and JSON/GLB persistence.
Native browser QA verified all20types,drag insertion and movement,color/rotation,
invalid-edit preservation,language toggle,reload and actual downloads.13Node and
60Python tests PASS;2export validations including all20objects PASS. Demo at
`http://127.0.0.1:8765/?demo=furniture` uses its own draft;main manual draft retained.
All20 GLB324,688bytes;source JSON7,500bytes. Hashes in phase1a-002 evidence.
No new dependencies,GPU work or1B/pipeline changes. Basic static meshes;no
collision solver,wall attachment or folding animation. Next:owner layout feedback.
See PHASE1A-002-windows-01.md. Prior presentation brief is a pre-furniture snapshot.

Owner paused development/model experiments. PRESENTATION-002 supplies a12-slide
English results brief and local ZIP with11existing actual visual assets,brief and
SHA256 manifest. No new deck/browser capture;fresh1A/1B capture instructions are
included. Existing owner presentation preserved. See presentation authoring brief
and PRESENTATION-002 handoff. Further implementation awaits owner instruction.

PHASE1B-004 completed the owner's MVInpainter trial. Independent native
`.venv-mvinpainter`, pinned full F256/RAFT weights verified;4real GPU runs plus
2matched SD256 baselines.2views peak allocated3.9259GiB,4views4.3716GiB,
8views5.2610GiB (whole-board sampled7.0781GiB); no OOM. MV inference12.541–16.785s,
worker31.715–59.607s; these are individual appearance trials excluding prior
reconstruction/reference generation, not complete empty-room latency.

Official sample: shoes removed across target views with generally coherent rug
continuation; useful selective-removal prototype. Desk: furniture-like forms
remain; matched256 photometric discrepancy worsens forward55.390->62.013 and
improves reverse62.360->44.857. This proxy is not accuracy. First edited anchor
is fixed and already flawed on Desk. No full-room quality claim or new geometry.
Actual paired screenshots/contact sheets and Desk GLB/PLY exports are local;
portable hashes/metrics in phase1b-004/validation.json. Preserved two failed
inference attempts and documented native import/PyTorch compatibility fixes.

Validation:60Python tests PASS,4actual artifact validations/2matched comparisons
PASS,dependency check/repo guard/diff check PASS. Live1A and existing1B HTTP200
byte-identical; all application and baseline paths unchanged versus base54f480c.
No service restart/UI integration. Corrected1B remains unfinished; prototype
progress remains valuable. Next PHASE1B-005: clean reference/masks and controlled
overlapping captures, then larger furniture targets and3D validation. See
research/experiments/PHASE1B_004.md and PHASE1B-004-windows-01.md for resume steps.

### Previous core-stack pilot

PHASE1B-003: owner accepted approved core stack for actual execution. Separate
native `.venv-defurnish` installed/locked; pretrained files SHA verified, inference
offline.2mask-only+4full sequential GPU pilots on official House,Office,paired Desk.
House v1/v2 defurnishing18.875475/19.847204s,Desk2views23.847807s,Office17.936025s;
max stage PyTorch allocated3.2436GiB, no OOM. Times exclude original reconstruction
and finalZIP. Full texturedGLB/PLY/roomJSON/masks/images/metrics/ZIP exported;
four independent source-preservation/export checks PASS. See PHASE1B_003.md and
phase1b-003/validation.json for exact stages,scope,profiles and payload hashes.

Quality FAIL: generated/residual furniture,distorted texture,inconsistent views
and unsupported hidden geometry. No aligned reference/accuracy. Conditional1B
integration is HELD; no app/1A/1B/static code change or service restart.1A served
byte-identical HTML; baseline configuration/locks/source unchanged. Task remains
ready_for_handoff,corrected1B unfinished. Next PHASE1B-004: method review on actual
failure evidence before another architecture/training; only integrate after a
coherent empty3D result passes. Handoff PHASE1B-003-windows-01.md.

### Prior survey state

PHASE1B-002 pretrained survey complete: official source revisions, license
metadata, checkpoints and six pinned weight HEAD200 responses audited. No new
weights downloaded, environments installed, GPU inference or app changes.
Owner clarified target includes automatic textured empty-room completion; the
simple-material-only suggestion is superseded. No full inspected stack has
verified RTX4060 8GB execution. Strongest practical proposal combines existing
geometry with small segmentation models and SD1.5/one structural ControlNet;
MVInpainter-F is a conditional multi-view pilot, not a proven8GB integration.
Matterport public repositories inspected are websites, not released inference
packages; SeeingThroughClutter has API/large-model/license issues for local reuse.
Full source/weight/license/runtime analysis and pilot plan are in
research/survey/PHASE1B_PRETRAINED.md.1A and the running service remain unchanged.
Next: PHASE1B-003 for stack acceptance and measured isolated pilots before UI
integration. Validation/handoff: PHASE1B-002-windows-01.md.

### Earlier scope correction

Owner corrected Phase1B: reconstruct a furnished room from phone photographs
(possibly four viewpoints), remove movable contents and produce an empty3D room.
Existing plane proposals plus a manually dimensioned shell do not meet this goal.
PHASE1B-001 is reopened; furniture segmentation, 3D removal and occlusion handling
are absent. Preserve raw evidence and1A; no runtime/model/UI changes in this
scope-analysis task. ADR-0012 and docs/PHASE1B.md define the revised target.

Next: evidence-based survey of semantic separation and structural completion,
then an explicit implementation plan. Never report inferred hidden surfaces as
observations. Current request is analysis, not new architecture installation.
Validation and resume details: SCOPE-001-windows-01.md.

## Historical proposal-helper completion — 2026-12-13 (Asia/Taipei)

PHASE1B-001 complete: separate `/phase1b` actual single/multi reconstruction,
plane-candidate evidence, unknown-value review and isolated1A editor transfer.
Manual1A remains at `/`; original tab/undo session and stored JSON unchanged,
confirmed with a fresh manual page. Raw predictions, partial-room evidence,
model workers/environments/checkpoints and old demo/Lab remain preserved.

Actual official Desk tests: API Quick0.976890s inference/9.902349s worker total,
peak1,188,314,112bytes; API Multi1.375119s/29.757063s, peak3,741,598,720bytes.
Browser Quick upload0.571744s/6.839081s; browser Multi1.031301s/13.846506s.
These are individual functional executions with differing warm/cold conditions,
not a controlled ranking. Quick found1 plane candidate, Multi2; all complete
dimensions/thickness remain unknown until review. No accuracy is fabricated.

52 CPU/API and10 Node tests PASS; actual upload/generation/geometry/depth/history/
EN-VI, missing-value/duplicate-role/duplicate-file rejection, separate-tab review,
edit/reload and JSON/GLB lineage verification PASS. Browser entered test values
6×5×3m/0.15m, changed width to6.2m and added one manual door. Independent export
verification passed; these dimensions are operator inputs, not predicted values.
Old geometry is cleared during source changes. Two phase tabs retained, server
8765 running. See PHASE1B-001 handoff, docs/PHASE1B.md and tracked validation.

Next: owner captures with orientation/reference evidence, stronger semantic plane
validation and explicit source/editor alignment before automatic complete room
claims. Automatic openings/columns, Mac/mobile/Unity remain unimplemented.

## Completed Phase1A state — 2026-12-13

PHASE1A-001 complete: Three.js manual room editor is the main page. Interior
dimensions/thickness, door/window openings and rectangular columns support
add/edit/delete, bounds/overlap rejection, selection and Undo/Redo. Interactive
camera presets/orbit/zoom/pan/reset, cutaway and ceiling visibility work. JSON
save/import, local autosave and canonical GLB export preserve user-defined
provenance. Optional actual reference photos stay local; no inference occurs.
Prior AI demo remains `/reconstruction`, Lab `/lab`, original adapters/runtimes
untouched for1B. No Unity/mobile deployment or automatic room extraction.

Validation:45 CPU/API +8 Node tests, syntax/doctor/repository/whitespace guards
PASS. Browser creation, CRUD, click selection, invalid edits/overlap/resize,
invalid/legacy JSON rejection, JSON reopen, reload persistence, photos/EN-VI and
downloads PASS. Final downloaded JSON/GLB independently verified:5×4×3m manual
fixture,5 components,2 reference metadata records; openings on all four walls,
complete floor/ceiling, exact column bounds, source metadata and no viewer
helpers. These are functional fixture checks, not AI accuracy measurements.
Initial Windows `.mjs` MIME issue and camera damping reset corrected; exporter
asset list fixed to actual pinned r180 module, no new runtime dependency.

Source in isolated feat/windows/phase1a-room-editor worktree, preserving original
checkout's modified PPTX. Local server8765 uses original data root and new static
code. Browser/binaries remain local; checksummed small report committed. See
docs/PHASE1A.md and PHASE1A-001-windows-01.md for exact commands/resume steps.
Next: Phase1B survey/conversion of actual reconstruction into editable structure
with explicit observed/inferred/user-defined provenance; owner references still
needed before accuracy/calibrated dimensions. Mac/mobile not tested here.

## Completed demo state — 2026-12-07 (Asia/Taipei)

DEMO-002: main `/` now selects compatible installed models for Quick/Multi,
with persistent English/Vietnamese header toggle. Original baseline workers
remain; DA3/Pi3X/MapAnything Quick reuse actual Lab adapters/isolated runtimes.
Actual main-page DA3 Base two-view Generate completed: inference1.791292s,
worker+geometry8.231208s, peak900,967,936bytes,117,600 points/51,576 triangles,
rawGLB1,064,236bytes. Pi3X one-view API run:3.635551s inference,
34.073725s worker+geometry, peak6,028,887,552bytes. Individual functional checks,
different profiles, no accuracy/quality ranking. All GLB/PLY/depth/NPZ/pose/room/
ZIP exports verified; missing dimensions null. Browser full/20k simplified/PLY,
EN/VI during inference, reload preference/history/model identity PASS. Original
MoGe/MapAnything upload-to-export regression PASS;44 CPU/API tests PASS, doctor
and JS syntax PASS. Local server8765 retained. See DEMO-002 handoff/evidence.
Next: owner reference captures and artifact/Mac handoff; three-view main profile
and Mac rendering are not measured. Omega/Loop blockers remain unchanged.

## Completed laboratory state — 2026-12-07

LAB-001 is implemented and executed on feat/windows/reconstruction-lab. Published
source checkpoint 2be8323 includes the shared memory and isolated runtime locks;
final UI/evidence commits follow on the same branch. `/lab` provides six executed
models, registry/model controls, versioned datasets, raw/refined/TSDF inspection,
sequential durable benchmarks, actual metrics/exports/history and dual 3D viewers.

Two full six-model pilots each passed 52 GPU runs (13 warmups + 39 measured),
including one clean-source execution from 2be8323 with recorded source hashes.
39 actual raw/refined/TSDF output sets and CSV/XLSX/JSON/Markdown/12charts/ZIP
verified per pilot. Real controls passed: bounded OOM/continuation, exact retry,
cancel, later inference, resident unload allocated/reserved0, atomic ZIP and
metrics-only retention. Browser DA3 generation, history/reload, dataset reorder,
filter/sort/charts/dual viewer, fullscreen/reset/PNG and models retention passed.
Baseline Quick/Multi real upload-to-export regression passed; both original
runtime pip checks pass. Final CPU/API suite: 43 tests PASS, source guards and JS
syntax PASS. Details and exact commands are in LAB-001-windows-01 handoff.

Verified blockers: Omega HTTP401 GatedRepo; Loop upstream compatibility guard
rejects MapApacheV1; Pi3X BF16 no kernel, explicit FP16 succeeds. Source-checkpoint
pilot has clean provenance; earlier development run is explicitly labeled. No
owner photos/ground truth, accuracy, calibrated complete room dimensions, 4–32
view feasibility, Mac/mobile result or observed GitHub CI is claimed. Next:
owner captures/reference evidence and private artifact transfer/Mac import; gated
models require a separate access/compatibility task. Local server remains on8765.

## Previous completed Phase 1 state — 2026-12-06 (Asia/Taipei)

PHASE1-001, VISUAL-001 and MULTIVIEW-001 are implemented and executed on Windows.
Current handoff branch feat/windows/phase1-multiview is published; original MoGe
baseline/locks are preserved. Local FastAPI/Three.js demo runs on port 8765 with
real Quick Scan and Multi-View generation, durable test cases/history and exports.
Binary artifacts remain local/ignored/checksummed. No ground-truth accuracy,
complete room dimensions, remote CI or mobile result is claimed.

## Updates

- MULTIVIEW-001: official Apache V1 MapAnything, separate Windows NumPy 2.1.3
  runtime, exact source/checkpoint/DINOv2 code pins and strict shared-alias-aware
  safetensors loading. Three actual two-view/518 runs succeeded without OOM;
  373,002 points, 176,850 full triangles, 19,999 LOD, 3,741,598,720-byte allocator
  peak. Uploaded matched-case inference: MoGe 1.076596 s vs MapAnything 1.663934 s;
  worker totals 8.587577 vs 26.004281 s, individual executions rather than ranking.
  Per-view arrays matched exactly over these three same-GPU runs.
- Four genuine single-image cases executed: house, office, restaurant, Desk.
  All exports reload and downloaded ZIP CRC/SHA checks pass. Qualitative review
  found gaps/thin fragments and missing room closure; multi-view adds the second
  wall-side view but does not demonstrate overall geometry-quality improvement.
- 35 CPU/API tests PASS; both pip checks PASS; JS syntax PASS. Live upload/case/
  Quick+Multi E2E PASS, pose/gauge/intrinsics/depth/GLB/schema validation PASS.
  Browser actual generation in both modes, full/LOD/PLY render counts, both depth
  views, orbit/zoom/pan/reset and camera-pose download hash verified. Small UI
  selection-race and input-label issues corrected. Local server intentionally kept.
- Three integration failures remain in history/evidence, with elapsed/allocator
  metrics: package name collision, upstream Hub lookup and shared-alias loading.
  Fixed before successful runs; no fake prediction or ignored required weights.
  Open3D synthetic sample excluded. No user room capture or ground truth yet.
- Room remains partial with two unclassified multi-view plane candidates and all
  dimensions null. Next: owner overlapping captures/gravity/reference evidence,
  view-indexed plane support/merging research, Mac import and artifact transfer.
  See PHASE1_MULTIVIEW_001.md and MULTIVIEW-001-windows-02.md for exact resume steps.

- VISUAL-001 source checkpoint cb2da93 (base b7d8826), now included in multi-view.
  FastAPI loopback service, isolated real GPU jobs, original-photo upload,
  locally cached Three.js viewer, partial room display and actual exports are
  implemented. 33 CPU/API tests PASS outside the sandbox; JS syntax check PASS.
  Sandbox asyncio socketpair initialization caused the initial TestClient hang;
  outside-sandbox live CUDA/API and Windows browser E2E subsequently passed.

- Changes: official-source review of all five requested models; isolated pinned
  Windows runtime; strict local-weight MoGe-2 adapter; finite/outlier filtering,
  discontinuity-safe colored point cloud/mesh, optional quadric simplification,
  PLY/GLB/maps/camera/provenance exports, measured timings and allocator peaks;
  experimental RANSAC/room schema, validation/preview and viewer ZIP tooling.
- Hardware: RTX 4060 Laptop 8,188 MiB, i9-14900HX, Windows 11, Python 3.12.10,
  torch 2.7.1+cu128. Pinned official weights/sample pass SHA-256 verification.
- Runs 001/002 (clean source af16df6): inference 0.646/0.616 s; total 4.097/2.550 s;
  1,191,056,384-byte peak allocated GPU memory; exact equality of depth, pointmap,
  masks and normals. 390,952 colored points and 189,916 mesh triangles.
- Run 003 (clean source 3a3e5fd): requested 20,000-face simplification produced
  19,999 triangles, 10,636 vertices and a 411,180-byte GLB; total 3.024 s including
  checkpoint verification. Same raw geometry arrays as the first run.
- Validation: 27 tests PASS in .venv-moge2; pip check PASS; actual PLY/GLB reload,
  array repeat comparisons and room JSON Schema validation PASS. Maximum camera
  reprojection error 0.000142494 px. Viewer ZIP CRC and file hash roundtrip PASS.
- Room estimation: two unverified wall candidates; floor/ceiling and room bounds
  are undetermined. All dimensions null, status partial; camera-up is an explicit
  assumption. No calibration or unseen-surface completion was applied.
- Publication: source checkpoint 3a3e5fd was pushed and verified on origin task
  branch. Source/context result commits continue there; main was not modified.
- Limitations: no ground-truth dimensions/accuracy, private capture test,
  external artifact transfer, macOS/Unity/Xcode/iPhone/Android validation or
  observed remote CI result. No real OOM occurred; OOM control flow is simulated.
- Next: verify private ZIP transfer and Mac CPU/import conventions; collect
  overlapping views, gravity evidence and a measured reference. Broader mobile/
  system survey and new implementation need their own scope.
- Detailed evidence: research/experiments/MOGE2_HOUSEINDOOR_001.md and
  docs/handoffs/PHASE1-001-windows-02.md. INFRA-001 history remains in its handoff.

Final viewer race regression: selecting an output while the previous GLB was
still downloading could render both objects. Latest-load generation checks now
dispose stale arrivals; actual rapid raw/TSDF/refined switching stays at exactly
19,999 refined triangles instead of 51,576 + 19,999. Browser recheck PASS. This
UI correction does not alter raw predictions or clean-source benchmark values.
Final restart retained all52 historical rows, six verified runtimes and idle GPU.
Download Model HTTP action also passed using existing pinned source/runtime/weights.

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

PHASE1C-004 adds optional400character background description to1C SD-ControlNet. Empty input preserves original prompt. UI disables text for LaMa;API rejects unsupported text/model combinations. Effective prompt saved locally;no new dependencies or1A/1B changes. Quality improvement remains unmeasured;VLM integration requires a separate feasibility survey.

PHASE1C-005:optional local SmolVLM-256M integrated into1C with separate Suggest/Use/edit flow. Existing isolated runtime reused unchanged.4actual trials retained;final public Desk browser VLM4.9775s inference/15.8809s worker/0.6521GiB allocated. Draft wall color correct;floor/lighting unsuitable and filtered. Actual reviewed-prompt SD removal11.0248s/26.0977s/3.1778GiB;outside-mask preservation verified.67Python tests,JS/repo guards and browser adoption/selection/language checks PASS. No measured quality gain;1A/1B unchanged. See PHASE1C-005 handoff and phase1c-005 evidence.

PHASE1C-006:owner requests actionable empty-room prompts and automatic filling. Fixed empty-room intent is composed with filtered VLM observations;this template is explicit in metrics,not presented as new VLM reasoning. New suggestion automatically fills editable field;no Use button. Selection changes clear untouched automatic draft,manual edits retained. SD custom prompt is placed first to avoid burying intent after default text. Masks and1A/1B unchanged;Select all still required for all detected objects. No new model or quality claim.

PHASE1C-006 done,windows/codex,`codex/phase1c-empty-room-prompt`:68tests,real browser automatic prompt/29selected-object SD completion and2export validations PASS. Effective prompt priority verified. Shared handoff PHASE1C-006-windows-01.md. No quality gain claim;next owner feedback and matched quality comparison.

PHASE1C-007 in_progress:owner-authorized five-model trial preparation. Official source/weights pinned;FLUX access probe401 GatedRepoError,not executed. Existing isolated runtime imports ObjectClear/SDXL/Qwen2B unchanged. Official Qwen4B Q4+Q8 projector verified;large remaining downloads resumable. CUDA runtime download slow/interrupted;Vulkan official runtime is a separate explicit profile. Sequential suite will run verified primary profiles and retain failures. No new GPU result or quality improvement claimed yet.

Actual first VLM trials:Qwen2B v1 completed6.1113s inference,4331511296bytes
peak allocation;response is a generic remove-furniture instruction. Native4B
first completed generation but failed measurement validation because default
verbosity hid device logs;failed attempt retained. Explicit Vulkan0/projector,
fit off,verbose device logs and ephemeral authenticated loopback rerun confirms
37/37layers GPU offloaded. Raw API/image payloads and ephemeral auth are redacted
from local native log. A separately named empty-room-v2 prompt trial for both
VLMs will test visible material/color descriptions rather than generic removal.
No quality or speed ranking from these individual different-backend runs.
