# Decisions

Append ADRs with ID, date, status, context, decision, consequences and revisit
trigger. Supersede explicitly; preserve earlier reasoning. Architectural
decisions require evidence from the technical survey and owner acceptance.

## ADR-0001 — Monorepo and repository memory

- Date: 2026-12-06 (Asia/Taipei)
- Status: accepted for infrastructure, within requested scope.
- Context: two agents on separate operating systems must resume each other's work.
- Decision: one private monorepo, task branches, root shared memory plus unique
  handoff records, relative paths and normalized text. One writer per branch.
- Consequences: shared documents need semantic merge review; task completion
  includes documentation and validation. GitHub settings require remote access.
- Revisit: repository scale or release isolation makes a monorepo impractical.

## ADR-0002 — Keep research choices open

- Date: 2026-12-06 (Asia/Taipei)
- Status: accepted for infrastructure.
- Context: no technical survey has been completed.
- Decision: only Python 3.12 standard-library infrastructure tooling is installed;
  mobile/backend/ML frameworks, model architecture, inference formats, datasets
  and hardware-specific dependencies remain undecided.
- Consequences: no app builds, inference, training, product APIs or performance
  claims in this bootstrap. Runtime environments can use other Python versions
  if future compatibility evidence requires them.
- Revisit: owner accepts `SURVEY-001` and a documented stack proposal.

## ADR-0003 — External immutable binary artifacts

- Date: 2026-12-06 (Asia/Taipei)
- Status: policy accepted; storage provider/tool adoption pending.
- Context: datasets, room captures, checkpoints and run outputs are large/private.
- Decision: Git tracks code/config/small summaries and immutable artifact metadata;
  payloads stay in private external storage with SHA-256 verification.
- Consequences: a code commit alone is insufficient for experiment reproduction;
  artifacts must be uploaded and independently downloaded before handoff. DVC
  and a tracker may be evaluated without assuming either is installed.
- Revisit: ARTIFACT-001 selects a provider and validates two-machine access.

## ADR-0004 — Owner authorizes Phase 1 MoGe-2 baseline

- Date: 2026-12-06 (Asia/Taipei).
- Status: accepted by the owner's attached Phase 1 implementation request.
- Context: the owner now explicitly requests official-source model comparison
  and an executed pretrained MoGe-2 indoor reconstruction baseline.
- Decision: supersede ADR-0002's infrastructure-only restriction for Phase 1:
  install an isolated inference environment, pin official MoGe-2 source/weights,
  export measured visible geometry and an experimental partial room description,
  record real timings and test behavior. Keep model adapters interchangeable.
- Consequences: no training, no switching to MoGe-3 because main moved forward,
  no Phase 2-5 implementation or mobile deployment. Unity viewer integration is
  a future macOS handoff. Full room structure and metric scale are estimates,
  not surveyed measurements; insufficient evidence must produce partial output.
- Revisit: real baseline measurements, calibration/multi-view evidence and
  subsequent explicit owner instructions.

## ADR-0005 — Measured low-memory baseline and partial geometry contract

- Date: 2026-12-06 (Asia/Taipei).
- Status: implemented and experimentally verified for this sample.
- Decision: pin official MoGe-2 source/ViT-S Normal weights in configs/moge2.json;
  Windows CPython 3.12.10, torch 2.7.1+cu128 and a complete dependency lock.
  Keep a model-neutral metric point/depth/mask/intrinsics contract. Use OpenCV
  camera coordinates for raw maps/PLY and diag(1,-1,-1) for glTF GLB, meters,
  without recentering or rescaling. Verify checkpoint hash and strict state keys.
- Evidence: clean-source GPU runs af16df6/3a3e5fd succeeded on RTX 4060 Laptop
  8 GB; arrays repeat exactly here, with a 1,191,056,384-byte allocator peak.
  Detailed measurements are in research/experiments/MOGE2_HOUSEINDOOR_001.md.
- Consequences: scale remains learned/uncalibrated. A single RGB view exports
  visible geometry and a partial room schema with null dimensions. Plane
  envelopes/corners are inferred candidates, never added as measured surfaces.
  Quadric LOD changes approximation/boundaries; preserve original mesh for
  comparisons. Binary outputs remain outside Git; transfer a checksummed ZIP.
- Revisit: verified floor/gravity/reference scale, additional views, quantitative
  accuracy evidence, cross-hardware tests or a later approved model adapter.

## ADR-0006 — Owner-authorized local Phase 1 visual demo

- Date: 2026-12-06 (Asia/Taipei).
- Status: accepted within the owner's explicit Visual Demo request.
- Decision: local FastAPI on loopback, static Three.js modules pinned/cached with
  npm integrity checks, one isolated MoGe-2 worker process at a time. Generate
  both full/LOD exports from one prediction using the existing pipeline and room
  schema. Keep original photo, actual measured metrics and unknown dimensions.
- Consequences: no public deployment/auth service, external inference or CDN
  runtime; GPU work does not block the HTTP process. Uploads/jobs/outputs stay in
  ignored local storage. The running localhost service is intentionally retained
  for user access; source/context stay in the existing monorepo.
- Revisit: measured UI/browser evidence, later multi-user deployment or a separate
  explicitly requested mobile/backend integration scope.

## ADR-0007 — Owner-authorized isolated MapAnything multi-view research

- Date: 2026-12-06 (Asia/Taipei).
- Status: accepted scope; actual execution results are recorded separately.
- Decision: preserve the executed MoGe-2 baseline and add the official Apache V1
  MapAnything checkpoint/source at immutable revisions in configs/mapanything.json.
  Use a separate Windows environment, supported memory-efficient inference and a
  bounded 2–4 view profile, with recorded lower-resolution retry on real CUDA OOM.
- Consequences: NumPy 2.x in MapAnything does not alter the MoGe NumPy 1.x runtime.
  V1 is the smaller official release, not the latest giant checkpoint. All new
  generation uses real inference. Cases record input identity; every job records
  terminal success/failure, metrics and its own outputs. Ground-truth accuracy and
  complete room coverage remain unknown; raw counts are only support proxies.
- Geometry: retain original camera poses plus a rigid first-camera gauge, learned
  uncalibrated metric scale, per-view observed mesh concatenation and partial room
  schema. No watertight completion, inferred hidden walls or invented dimensions.
- Revisit: actual Windows VRAM/quality evidence, owner capture with sufficient
  overlap, gravity/reference measurements, then parametric constraints research.

## ADR-0008 — Owner-authorized reconstruction laboratory and explicit evidence

- Date: 2026-12-07 (Asia/Taipei).
- Status: accepted scope, implemented and validated with real GPU/API/browser execution.
- Context: the owner requests actual additional model integrations, conservative
  refinement and repeatable sequential benchmark tooling while preserving baselines.
- Decision: central pinned registry, separate DA3/Pi3X environments, model-native
  inference with strict weight loading, immutable raw maps, shared GPU gate,
  durable local manifests/experiment records and explicit measured failures.
  LoopVGGT is an optional compatibility-gated optimization, not a model.
- Consequences: no silent benchmark fallback on OOM; retry is a new experiment
  with original settings/input identity. TSDF is interpolation near predicted
  observed support, not unseen structure. Relative scale stays distinct from
  learned uncalibrated metric estimates. Accuracy needs an explicit verified
  reference protocol; no ranking based on counts. Omega access is blocked and
  current Loop layout is incompatible, so neither is claimed as executed.
- Evidence: LAB_MODELS.md, laboratory reports and LAB-001-windows-01 handoff.
- Revisit: official access grant, compatible Loop backbones, measured larger
  profiles, owner reference captures, or explicitly authorized mobile/parametric work.

## ADR-0009 — Reuse Lab adapters from the main viewer

- Date: 2026-12-07 (Asia/Taipei). Status: accepted owner request, implemented.
- Decision: registry-backed model selector on `/`; retain original MoGe Quick
  and MapAnything Multi pipelines; bridge other selections to the existing
  versioned Lab dataset/worker/export contracts. Keep raw model scale and room
  schema. Distinguish Lab timing scope from original pipeline totals.
- Consequences: no duplicate model runtime or environment, no implicit model
  substitution; unavailable models disabled. Main profile is explicit280px,
  native registry precision/confidence0/20k target. Advanced settings stay `/lab`.
  EN/VI localization operates on UI text only; raw JSON stays reproducible.
- Evidence: DEMO-002 handoff and actual GPU/browser/export validation.

## ADR-0010 — Owner-authorized manual parametric Phase1A

- Date: 2026-12-13 Asia/Taipei. Status: accepted, implemented and validated.
- Context: owner/professor revised milestones: first create an editable empty
  room from supplied measurements; automatic photo-derived proposals follow.
- Decision: reuse pinned Three.js, introduce a separate manual parametric room
  document/editor at `/`, preserve prior demo at `/reconstruction` and Lab/APIs.
  Interior meter dimensions and explicit rectangular/user-defined provenance;
  manual door/window openings and columns. JSON is editable source, GLB derived.
- Geometry: partition/merge wall panels around rectangular openings, with wall
  thickness/reveals/corner fills; no runtime CSG or painted-on openings. Viewer
  cutaway/helpers are not exported. Bounds/overlaps validated transactionally.
- Consequences: no automatic measurements from photos in1A; reference images
  are local-only, metadata-only in JSON. No repurposing the observed partial-room
  schema as calibrated complete geometry. No new model/environment or Unity SDK.
  Isolated source worktree can reuse explicit data root without moving weights;
  only one inference service may own a given data root at a time.
- Evidence:45 Python/8 Node tests, real browser CRUD/import/export and independent
  exported geometry validation. See PHASE1A-001 handoff and small validation report.
- Revisit: Phase1B proposal conversion with reference/scale evidence, nonrectangular
  layouts, persistence beyond a browser draft, or approved Unity/mobile work.

## ADR-0011 — Separate evidence proposals and user-reviewed room completion

- Date: 2026-12-13 Asia/Taipei. Status: accepted owner request, implemented.
- Decision: add `/phase1b` alongside manual1A, reuse original actual GPU profiles,
  expose existing fitted planes/inferred outlines with explicit unknown extents.
  Never substitute bbox spans for room dimensions or treat unverified geometric
  categories as architectural ground truth. No new model/environment selected.
- Review: unique user-assigned boundaries can supply optional near-parallel
  separation estimates, gated by supported scale and explicit user acceptance.
  Complete width/length/height/thickness and rectangular-shell confirmation are
  required to produce a parametric copy; missing values remain null beforehand.
- Persistence: immutable proposal/review records, separate local keys for each
  reviewed editor copy; no replacement message or write to the manual1A draft.
  Source decisions/planes remain in JSON/GLB; later edits record user overrides.
- Consequences: source/editor spatial alignment is not established. Hidden
  boundaries are user-approved completion. Automatic openings/columns remain
  unsupported. Original reconstruction evidence stays unchanged for evaluation.
- Evidence:4 real GPU executions,52 Python/10 Node tests, actual browser upload/
  review/transfer/export and byte-identical original manual JSON preservation.
- Revisit: verified captures/reference/orientation, semantic validation and
  spatial registration evidence before automated complete-room reconstruction.

## ADR-0012 — Correct Phase1B to photo-derived empty-room reconstruction

- Date: 2026-12-14 Asia/Taipei. Status: owner-corrected scope; implementation pending.
- Context: the owner explicitly rejected the proposal/manual-shell workflow as
  the intended1B. Historical ADR-0011 describes an implemented support tool,
  not completion of the corrected milestone.
- Decision: input furnished-room phone photographs, reconstruct actual geometry,
  separate architecture from movable contents, remove contents in3D and produce
  an empty architectural room. Keep manual1A and raw furnished reconstruction.
  Four viewpoints are a possible capture pattern, not a completeness guarantee.
- Missing modules: semantic masks consistent across views, masked3D removal,
  architecture fitting/registration and handling newly exposed occluded regions.
  Deleting object triangles alone leaves holes. Another view can supply observed
  support; unobserved completion must remain inferred and reviewable.
- Consequences: do not replace scene reconstruction with a manually entered box
  and call it automatic removal. Automatic dimensions remain estimates unless
  calibrated/validated; unknowns require user correction. Initial proposed
  output is editable architectural geometry with simple materials; photorealistic
  texture/shadow completion is a separate research requirement, not promised.
- Acceptance: real same-room inputs, preserved raw result, furniture-free3D
  architecture coherent under camera rotation, explicit holes/inferred regions,
  user correction and JSON/GLB exports. Existing tests do not prove these properties.
- Current action: analysis and shared-memory correction only. No new model,
  environment, inferred geometry or performance claim added. Survey before
  selecting a segmentation/completion architecture.

## ADR-0013 — Pretrained defurnishing survey and full automatic target

- Date: 2026-12-14 Asia/Taipei. Status: survey complete; stack is proposed, not
  accepted for implementation or verified by execution.
- Context: owner rejects stopping at simple geometry and requests pretrained
  methods/code/weights suitable for8GB, plus a1B integration proposal preserving1A.
- Scope clarification: completed textured empty3D output is the target; generated
  hidden regions remain inferred. Optional1A correction must not substitute for
  automatic defurnishing. Supersedes ADR-0012's suggested simple-material endpoint.
- Proposal: retain original reconstruction; evaluate small semantic/instance
  segmentation plus geometry-guided SD1.5-inpainting/one ControlNet. MVInpainter-F
  is a separate conditional multi-view pilot. Architecture fitting, completion,
  reprojection/UV consistency and editable transfer are still new work.
- Evidence: official metadata/code audit and six pinned weight HEAD200 responses.
  No inspected full pipeline is verified on the laptop8GB. No new weight payload,
  install, GPU inference, accuracy or performance result. Public Matterport trees
  are websites, not downloadable inference packages. Component license/access
  limitations are recorded individually; source licenses do not cover all weights.
- Consequences: preserve1A, raw geometry, baseline locks, shared GPU exclusion and
  observed/inferred provenance. Do not rebuild a scene from independent generated
  views and label it observed. Fixed named pilot profiles; real OOM is a failure,
  with any changed configuration a separate run. No new training authorized here.
- Revisit: owner stack acceptance, successful download/hash/import/GPU pilots,
  genuine room/reference captures and completion-quality evidence. See
  research/survey/PHASE1B_PRETRAINED.md and PHASE1B-002-windows-01.md.

## ADR-0014 — Execute approved8GB pilot, hold integration on quality failure

- Date: 2026-12-14 Asia/Taipei. Status: approved execution performed; integration held.
- Context: owner accepts surveyed core stack for actual isolated GPU tests and
  authorizes1B integration only if viable, preserving1A. Supersedes ADR-0013's
  survey-only restriction for those components, not new models/training.
- Decision: isolated native runtime,exact checkpoint/dependency pins,offline
  sequential inference under existing host GPU lease,immutable raw inputs,
  explicit separate v1/v2 configurations and observed/inferred export provenance.
- Evidence:2mask-only+4full actual pilots; all full profiles fit<=3.2436GiB peak
  allocated, no OOM,18-24s added processing excluding raw reconstruction/ZIP.
  GLB/PLY/ZIP/source-preservation checks pass; room-quality review fails on
  residual/generated contents,warping,seams and holes. No fabricated accuracy.
- Consequence: do not wire this into1B as a working empty-room generator.
  Keep app,1A,baseline environments and running service unchanged. Preserve pilot
  evidence and report ready_for_handoff with unmet quality/integration criteria.
  Generic inpainting plus this bounded-plane prototype has not solved the target.
- Revisit: PHASE1B-004 method review,then actual coherent3D quality evidence;
  only then conditional UI integration/E2E. New architecture/training requires
  its own survey/authorization. See PHASE1B_003.md and PHASE1B-003-windows-01.md.

## ADR-0015 — Isolated MVInpainter pilot and incremental quality evidence

- Date:2026-12-14 Asia/Taipei. Status: owner-authorized pilot executed.
- Context: owner requests actual MVInpainter tests,measured VRAM and preserved1A,
  and values partial research improvement despite imperfect empty-room outputs.
- Decision: execute official pinned F256/RAFT in a new independent native env;
  record necessary compatibility copies/hashes and strict pretrained restoration.
  Compare identical Desk views/masks/fixed edited references against prior output
  and a real matched256 SD-ControlNet baseline without forced texture reprojection.
  Test official4/8view removal samples separately,with explicit provenance.
- Evidence:4successful2/4/8view profiles,peak allocated3.9259/4.3716/5.2610GiB;
  2matched baselines,2preserved failed attempts,60passing tests. Author-sample shoes
  remove coherently;Desk removal remains poor and consistency proxy is mixed.
  See PHASE1B_004.md and immutable payload hashes in phase1b-004/validation.json.
- Consequences: partial improvements are publishable prototype observations;
  distinguish selective removal,memory feasibility,consistency proxies and final
  whole-room quality. No ground-truth accuracy. Fixed reference is an explicit
  input,not an automatically solved clean room. Appearance GLBs reuse old partial
  inferred geometry; they do not establish new MV geometry. Keep1A/app and baseline
  environments unchanged. No silent OOM fallback or training introduced.
- Next: cleaner anchors,reviewable masks and overlapping captures before expanding
  removal area and validating3D architecture. Corrected1B acceptance stays open.

## ADR-0016 — Manual procedural furniture in Phase1A

- Date:2026-12-14 Asia/Taipei. Status:owner-authorized and implemented.
- Decision: add20lightweight original procedural design assets to1A using existing
  Three.js;no external model downloads/dependencies. Optional `furniture` array
  in parametric-room1.0 keeps architectural `elements` unchanged and old imports
  valid. Positions are X/Z centers,Y base elevation;rotation is degrees aboutY.
- All furniture is user_defined,not reconstructed/detected. Validate rotated
  bounds/elevation,color,type and IDs;cap100items. Allow furniture overlap for
  manual layouts;do not claim collision clearance or automatic wall attachment.
- Canonical GLB contains furniture meshes,materials and metadata;JSON is editable
  source.20actual exported types checked,13Node/60Python tests pass. Model/1B work
  remains paused;this supersedes the general pause only for requested1A tools.

## ADR-0017 — Independent1C instance-selection and2D removal workflow

- Date:2026-12-14 Asia/Taipei. Status:owner-authorized and implemented.
- Decision:provide single-photo DINO/SAM2.1 instance masks and user-selected
  SD1.5/ControlNet removal independently of3D reconstruction. Reuse existing
  isolated runtime/weights;preserve original1A/1B and historical default profiles.
- Selected masks remain separate;union/dilation is explicit and outside pixels
  are retained exactly at1280px working size. v2 removal profile is separately
  named;optional text prompts leave original helper defaults unchanged.
- Evidence:8real jobs,63tests,actual browser/API/export validation. Small picture
  removal works with seams;TV can be regenerated. Counts are proposals,not
  exhaustive object coverage;no ground truth accuracy/full-room completion claim.
- Consequence:no new architecture/training or automatic promotion into1B.
  Owner can assess segmentation/removal directly before additional3D research.

## ADR-0018 — Survey-driven1C inpainting improvement proposal

- Date:2026-12-14 Asia/Taipei. Status:survey complete,execution proposal only.
- Context:owner reports expansion20 helps and requests a better-inpainting survey.
- Proposal:retain current reference;compare LaMa and PowerPaint v2-1 on identical
  source/selection/mask,then evaluate ObjectClear if its offloaded SDXL profile
  fits. Separate mask/ROI/blending changes from model comparisons.
- Evidence:official source/weight/license/dependency inspection,pinned public
  metadata and4HEAD200checks. No new model run or8GB guarantee;no training.
- Consequence:survey does not authorize installing all candidates or replacing
  live1C. Preserve baseline runtime/settings and require actual memory/quality
  evidence for promotion. See PHASE1C_INPAINTING.md and source-audit.json.

## ADR-0019 — Measured1C removal adapters and conditional promotion

- Date:2026-12-14 Asia/Taipei. Status:owner-authorized pilots executed.
- Decision:independent LaMa/PowerPaint environments and pinned pristine official
  sources. Strict pretrained loading,original learned PowerPaint task tokens,
  enabled safety checker and explicit component CPU offload. Keep original
  SD-ControlNet runtime/default and all1A/1B behavior unchanged.
- Evidence:6successful matched runs on frozen owner/official Desk image+mask20;
  no OOM,actual GPU allocation/times and outside-mask preservation verified.
  One original LaMa load failure is retained. No fake model or unrestricted
  pickle workaround. Original legacy metadata explicitly allowlisted.
- Promote LaMa only as an experimental optional1C model:TV removed but surrounding
  poster texture extends incorrectly. PowerPaint fits8GB but synthesizes unwanted
  contents on Desk;keep disabled in registry pending quality review. Memory
  feasibility is separate from quality acceptance;no accuracy without reference.
- Working mask expansion20px is identical within each case;512px native profiles
  differ in architecture/task prompts. Do not present timings as repeated speed
  rankings or claim full-room restoration. Owner result images remain local.
- See PHASE1C_003.md,phase1c-003/validation.json and latest handoff.

## ADR-0020 — Optional local VLM with explicit review

Owner authorizes a small VLM for1C. Use pinned official Apache2 SmolVLM-256M
in the unchanged isolated defurnishing runtime. Strict safetensors restoration,
local-only inference,shared GPU lease,process exit before inpainting. A context
crop plus three short questions is more usable than the tested red-box/free
caption prompts;all initial outputs remain in evidence. Exclude off-topic or
furniture-containing answers from adoption draft,retain raw answers. Require user
Use/edit before removal. Public case supports wall color only;floor/lighting
responses unreliable. No auto-inpainting,accuracy gain or hidden-structure claim.
No training/new runtime dependencies.1A/1B preserved. See PHASE1C-005 handoff.

## ADR-0021 — Automatic editable empty-room prompt

Owner explicitly supersedes ADR-0020 manual Use step:AI-generated draft fills
Desired background automatically;Remove remains a separate user action. Compose
fixed empty-room intent plus filtered VLM context,retaining raw answers and
composition provenance. Do not claim the tiny VLM independently wrote the task
instruction. Context capped120characters and requested prompt prioritized before
SD default suffix. Empty user prompt keeps historical behavior. Changing selection
clears untouched automatic text;manual edits survive. All detected-object removal
requires Select all;unmasked pixels and missed objects remain unchanged. No new
model,training,1A/1B changes or measured quality improvement implied.

## ADR-0022 — Expose executed candidates for owner experimentation

Owner explicitly requests direct use after PHASE1C-007 trials. Enable verified
ObjectClear and SDXL as experimental1C options and Qwen2B/4B as separate VLM
choices;preserve baseline defaults and1A/1B. Known imperfect results are visible
limitations,not a reason to withhold an authorized callable option. FLUX stays
access-blocked until weights are normally authorized. Text conditioning is
capability-based:SD/SDXL accept background text,ObjectClear uses its fixed task.
Auto-filled Qwen text combines explicit intent and bounded actual description;
raw response/provenance retained. Preserve strict outside-mask composition,
native raw output,shared GPU lease,offline verified loading and native/torch
memory distinctions. No general quality gain or hidden-geometry claim.
