# Task board

PHASE1C-008:done,windows/codex,branch `codex/phase1c-model-selectors`,base7fe5d80.
Owner wants actual use of tested candidates. Acceptance:selectable ObjectClear/
SDXL removers and Qwen2B/4B background VLMs in1C,actual user-upload inference,
editable prompt autofill,blocked FLUX explanation,shared sequential GPU,baseline
and1A/1B preservation,API/browser GPU checks and pushed shared handoff.
Touches1C registry/router/worker/frontend,new reusable verified XL/Qwen adapters,
targeted tests and docs. No dependency upgrades,new downloads or training.
Results:all four newly tested candidates selectable/callable;6actual browser GPU
jobs completed,auto-fill/manual edit/EN-VI/result+mask downloads verified.70/70
tests PASS,6artifact audits PASS. FLUX unavailable with access reason;1A/1B
preserved. Next:owner uses model choices on their images;quality artifacts remain
experimental. See docs/handoffs/PHASE1C-008-windows-01.md for exact resume.

Statuses: `todo`, `in_progress`, `ready_for_handoff`, `blocked`, `done`.
An owner is `<machine>/<agent>`; an unassigned task is not an exclusive claim.
Publish task claims before simultaneous work. Two agents must not claim the same
task/branch; split independent work into separate IDs.

| ID | Status | Owner | Branch | Acceptance / next step |
| --- | --- | --- | --- | --- |
| INFRA-001 | done | windows/codex | main (bootstrap only) | Scaffold, memory, config tooling and CI created; Windows checks and 11 tests pass. See docs/handoffs/INFRA-001-windows-01.md. |
| REMOTE-001 | in_progress | project-owner | main | Initial main commit and remote are available; verify GitHub main protections and required CI checks. |
| MAC-001 | todo | macos/codex | chore/macos/mac-001-bootstrap | Fetch Phase 1 branch; bootstrap/CPU geometry tests; verify transferred ZIP and Unity importer axes/units; record Mac results before deployment work. |
| ARTIFACT-001 | todo | unassigned | chore/shared/artifact-001-store | Agree private storage/transfer, access/retention/costs; verify viewer ZIP upload/download SHA-256 on both machines. No private dataset acquired. |
| SURVEY-001 | todo | unassigned | research/shared/survey-001 | Complete research/survey/README.md checklist, evidence matrix and proposal; obtain explicit owner acceptance; ADR for selected stack. |
| ENV-001 | blocked | unassigned | chore/shared/env-001 | Broader runtime locks await system survey; scoped Windows MoGe-2 and CPU geometry locks are complete under PHASE1-001. |
| PHASE1-001 | done | windows/codex | feat/windows/phase1-moge2 | Three GPU runs, verified exports/LOD and partial room schema, 27 passing tests, actual measurements, local viewer ZIP and Mac handoff. |
| ROOM-EVIDENCE-001 | todo | project-owner | TBD | Supply overlapping views, orientation evidence and measured reference before claiming complete room dimensions. |
| VISUAL-001 | done | windows/codex | feat/windows/phase1-multiview (includes cb2da93) | Real FastAPI/Three.js upload/inference/view/export; live GPU/API and browser QA passed; localhost 8765 retained. See MULTIVIEW-001-windows-02.md. |
| MULTIVIEW-001 | done | windows/codex | feat/windows/phase1-multiview | Official Apache V1 in isolated env; 3 real two-view runs, cases/upload E2E, actual comparisons, pose/depth/GLB/PLY, browser QA and handoff. MoGe baseline preserved. |
| MULTIVIEW-002 | todo | unassigned | TBD | Owner capture with better overlapping views/reference/gravity; broader multi-view scenes, 3–4-view VRAM evidence and plane-support/parametric constraints survey before new implementation. |
| LAB-001 | done | windows/codex | feat/windows/reconstruction-lab | Six models actually executed; two 52-run pilots (one clean published source), real OOM/retry/cancel/unload, raw/refined/TSDF, registry/datasets/dashboard/history/exports/browser QA, baseline regressions and 43 tests pass. Omega access and Loop incompatibility explicitly recorded; see LAB-001-windows-01.md. |
| LAB-002 | blocked | project-owner / unassigned | TBD | Optional Omega access requires official grant; Loop needs an actually compatible approved backbone. Current wrappers/checkpoints are disabled with verified errors. Do not infer permission to accept license/access terms or replace baselines. |
| PRESENTATION-001 | done | windows/codex | docs/windows/progress-presentation |15-slide ABC template PPTX,15-page PDF, speaker notes and actual screenshot/metric assets. All slides rendered/reviewed; original POTX unchanged. See presentation README and handoff. |
| DEMO-002 | done | windows/codex | feat/windows/demo-model-language | Main model selector and persistent EN/VI toggle; actual DA3 multi-view UI/Pi3X Quick API/export, original baseline regressions and44 tests pass. See DEMO-002-windows-01.md. Next: owner capture/Mac artifact verification. |
| PHASE1A-001 | done | windows/codex | feat/windows/phase1a-room-editor | Manual room dimensions/opening/column CRUD, 3D camera/selection, JSON import/save, canonical GLB and autosave;45 Python+8 Node tests and actual browser/export checks PASS. See PHASE1A-001-windows-01.md. |
| PHASE1B-001 | ready_for_handoff | windows/codex | docs/windows/phase1b-corrected-scope | REOPENED: intended target is furnished-room photos -> actual3D -> remove furniture -> empty architectural room, editable in1A. Existing proposal helper is implemented but insufficient. Missing semantic separation, 3D removal, occlusion handling and real-scene validation; see ADR-0012 and SCOPE-001 handoff. |
| PHASE1B-002 | done | windows/codex | codex/phase1b-pretrained-survey | Source/weights/license/8GB feasibility survey and concrete integration proposal complete; six pinned checkpoint HEAD200 checks, no new inference/install. See PHASE1B_PRETRAINED.md and PHASE1B-002 handoff. Corrected1B feature remains pending. |
| PHASE1B-003 | ready_for_handoff | windows/codex | codex/phase1b-defurnishing-pilot | Isolated approved core stack downloaded/verified;2mask+4full actual GPU pilots,~3.24GiB max allocated,18-24s defurnishing. Memory PASS, room-quality FAIL (residual/generated contents,warping/holes). Conditional1B integration held;1A/app unchanged. See PHASE1B_003.md and PHASE1B-003 handoff; next PHASE1B-004 quality-method review. |
| PHASE1B-004 | done | windows/codex | codex/phase1b-mvinpainter-pilot | Isolated MV-F256 port,4actual2/4/8view GPU runs,2matched SD256 comparisons,measured VRAM/time and real exports. Official selective removal promising;Desk mixed,not complete defurnishing.60tests+artifact checks PASS;1A/app/baselines unchanged. See PHASE1B_004.md and PHASE1B-004 handoff. |
| PHASE1B-005 | todo | unassigned | TBD | Controlled quality iteration: clean edited reference,reviewable masks and genuine overlapping captures; compare selective removal/consistency before expanding furniture area and3D completion. Preserve1A/raw evidence; no unapproved training. Owner capture can follow later. |
| SCOPE-001 | done | windows/codex | docs/windows/phase1b-corrected-scope | Corrected1B scope/acceptance and shared-memory handoff only; no application/model changes. See SCOPE-001-windows-01.md. |

PRESENTATION-002: done,windows/codex,`codex/progress-slide-handoff`. Owner paused
development;12-slide English brief and actual asset ZIP prepared for another AI.
No new model run/deck/browser capture;see PRESENTATION-002-windows-01.md.

PHASE1A-002: done,windows/codex,`codex/phase1a-furniture`.20procedural
furniture types,catalog and in-scene drag,editing,color/delete,JSON/GLB,
backward compatibility and actual browser/export validation. Touched editor,
parametric schema,export verifier,Node tests and shared memory;no1B/model changes.
13Node/60Python tests and2actual browser-export verifications PASS. See
PHASE1A-002-windows-01.md;next:owner layout feedback and optional finer assets.

Phase 1 MoGe-2 work is explicitly authorized by ADR-0004.

PHASE1C-001: done,windows/codex,`codex/phase1c-object-removal`. Separate
single-image instance segmentation and selected-object real inpainting page.
Reuse verified DINO/SAM2.1/SD-ControlNet env;no3D or1A/1B feature changes.
Acceptance:upload,individual masks/select,deselection/delete,inpainting/export,
GPU measurement,API/browser E2E and shared handoff. Touched new1C worker/router/UI,
app route registration/navigation and tests/docs.
8real GPU jobs,63Python tests and actual browser selection/removal/download PASS.
Small-picture removal works with seams;TV removal remains poor. Next:owner
captures,mask/recall feedback and targeted quality experiments;see1C handoff.

Broader architectural
choices remain subject to survey.

PHASE1C-002: done,windows/codex,`codex/phase1c-inpainting-survey`.
Survey better single-image removal after owner reports mask expansion20 helps.
Audit official source/weights/licenses/dependencies/8GB risks and propose mask,
ROI and adapter comparison plan. Documentation/metadata only;no installs,
downloads of weights,inference or live1C change.
Completed pinned metadata audit and4HEAD200checks;propose LaMa comparison,
PowerPaint v2-1 and conditional ObjectClear,plus separate mask/ROI experiments.
Next:owner accepts a named pilot before execution. See PHASE1C-002 handoff.

Broader architectural
choices remain subject to survey. REMOTE-001 is an external
setup dependency.

PHASE1C-003: done,windows/codex,`codex/phase1c-removal-model-pilots`.
Two isolated envs,verified weights,6real matched owner/Desk mask20px runs plus
preserved failed LaMa attempt. Actual VRAM/time recorded;LaMa experimental
selector enabled,SD default retained,PowerPaint quality promotion held. Actual
browser upload/segmentation/LaMa/download/EN-VI and2artifact validations PASS;
64Python/13Node tests PASS. Touched adapters/config/envs/pilot tooling,1Cworker/
router/UI and evidence/docs;1A/1B unchanged. See PHASE1C-003-windows-01.md.
Next task PHASE1C-004:owner result review,broader real masks and quality evidence
before promoting PowerPaint or changing mask/context processing;not implemented.

REMOTE-001 remains an external
setup dependency, not evidence that local infrastructure failed. Windows and
macOS may take separate survey subtasks after recording disjoint boundaries.

PHASE1C-004: done,windows/codex,`codex/phase1c-background-prompt`. Optional bounded background prompt for SD-ControlNet,EN/VI UI,exact effective prompt retained in local job metrics. LaMa explicitly rejects text;no VLM installed. Next:matched quality evaluation;no improvement claim.

PHASE1C-005: done,windows/codex,`codex/phase1c-small-vlm`. Owner authorizes small local VLM integration. Acceptance:verified pinned checkpoint,real GPU suggestion,review/edit before inpainting,shared GPU lease,UI/API validation and handoff. Reuse unchanged verified defurnishing runtime;preserve1A/1B.

PHASE1C-005 results:4real VLM trials plus public browser segmentation/removal;67tests PASS. Final reviewed draft retains correct wall color,omits unsuitable floor/lighting answers. No general accuracy gain. Next:owner review and broader matched image/mask/seed comparison before model promotion.

PHASE1C-006:owner requests actionable empty-room prompts and automatic filling. Fixed empty-room intent is composed with filtered VLM observations;this template is explicit in metrics,not presented as new VLM reasoning. New suggestion automatically fills editable field;no Use button. Selection changes clear untouched automatic draft,manual edits retained. SD custom prompt is placed first to avoid burying intent after default text. Masks and1A/1B unchanged;Select all still required for all detected objects. No new model or quality claim.

PHASE1C-006 done,windows/codex,`codex/phase1c-empty-room-prompt`:68tests,real browser automatic prompt/29selected-object SD completion and2export validations PASS. Effective prompt priority verified. Shared handoff PHASE1C-006-windows-01.md. No quality gain claim;next owner feedback and matched quality comparison.

PHASE1C-007: ready_for_handoff,windows/codex,`codex/phase1c-five-model-pilot`. Four accessible candidates actually executed;15attempts/12completed/3retained failures. ObjectClear/SDXL fit8GB but do not reliably empty the room. Qwen2B/4B generate richer background context,still need review. FLUX execution acceptance remains blocked:official401 gated access. Official SHA-verified weights,real outputs/metrics/local report and compatibility adaptation recorded;existing1A/1B/1C/envs unchanged,no new selector. Next:owner review;normal authorized FLUX access before a distinct trial,then broader matched quality evaluation before promotion. See PHASE1C-007-windows-01.md.
