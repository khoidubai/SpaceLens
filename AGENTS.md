# SpaceLens agent contract

Applies to every AI agent and contributor in this repository on both machines.
Repository files and Git history are the shared memory; local chat history is
never a prerequisite. Documentation is in English for agent portability; user
communication may be in Vietnamese. Do not copy secrets or private room captures
into task notes, prompts, commit messages, logs, or PRs.

## Required session start

1. Read this file, `PROJECT_CONTEXT.md`, `PROGRESS.md`, `TODO.md`, and
   `DECISIONS.md` before editing or executing project work. Read the relevant
   documents under `docs/` and the latest relevant `docs/handoffs/` records.
2. Inspect `git status --short --branch`, `git branch --show-current`,
   `git log -5 --oneline` (an initial empty repository has no log), and remotes.
   Preserve work already present. Never discard, reset, or stash another agent's
   changes automatically.
3. If a remote exists, fetch and check the intended base/handoff commit. Offline
   work is allowed, but record that remote freshness is unverified. Never merge
   over a dirty tree or switch branches with someone else's uncommitted work.
4. Identify the task ID, acceptance criteria, owning machine/branch, and touched
   areas in `TODO.md`. Read any referenced handoff and artifact manifests.
5. Run `python scripts/doctor.py` using Python 3.12, or the explicit environment
   interpreter. On macOS `python3.12` may be needed. Investigate failures before
   dependent work. Report what can and cannot be validated on this machine.

## Scope gate

The owner explicitly authorized Phase 1 pretrained MoGe-2 on 2026-12-06;
the baseline and experimental partial room module have now been executed.
See ADR-0004/0005, docs/PHASE1.md and the latest PHASE1-001 handoff. This scoped
authorization supersedes the earlier infrastructure-only gate. Maintain the
interchangeable adapter/geometry contract and original metric-scale provenance.
Do not select additional architectures, training/framework stacks, datasets,
backend or mobile implementations by assumption. Complete the relevant survey
with evidence and obtain owner acceptance, or follow a subsequent explicit
owner instruction. The five-model review does not authorize executing every model.
Unity is the owner's future viewer; mobile deployment and Phase 2-5 are outside
this task. No training from scratch.
The owner additionally authorized the local Phase 1 Visual Demo (FastAPI and
Three.js), real upload/inference/view/export and Windows browser E2E on 2026-12-06.
This does not authorize mobile/Unity deployment or Phase 2-5 features. Do not claim
reconstruction quality, runtime performance, or device support without evidence.

The owner now authorizes Phase 1 multi-view MapAnything integration, case
management and Quick Scan/Multi-View web modes. Keep MoGe-2 unchanged and isolate
MapAnything dependencies. Use genuine same-scene views, never duplicate/crop a
single image and label it multi-view. Owner photographs will be supplied later;
official demo samples may be used now with explicit provenance and limitations.

The owner explicitly authorizes LAB-001 advanced reconstruction/benchmark tooling,
DA3 Small/Base/Large, Pi3X, VGGT-Omega and optional official LoopVGGT configurations.
Preserve baseline environments and raw predictions. Benchmarks must not silently
change resolution, precision, subsets or geometry settings on OOM: record a failed
run and schedule a distinct explicit configuration. LoopVGGT is an optimization,
not another model. Save actual metrics, unsupported capabilities and failures;
accuracy requires a documented reference/alignment protocol. GPU work is sequential.

Owner authorizes PHASE1C-005:small local pretrained VLM for editable background suggestions in1C. Keep suggestions hypothetical,require user adoption,measure actual execution,preserve existing environments and1A/1B. No training.

Owner authorizes PHASE1C-007:try the five proposed pretrained removal/VLM candidates,ObjectClear,SDXL Inpainting,FLUX.1 Fill dev,Qwen3-VL2B and4B-Q4. Isolate dependency changes,preserve baselines,measure actual results and record access/VRAM failures. Do not accept interactive access agreements or bypass gated weights. No training.

## Shared working rules

Owner authorizes PHASE1C-008:expose the already executed ObjectClear,SDXL and
Qwen3-VL2B/4B in the working1C interface with actual inference,prompt autofill,
runtime availability and honest experimental labels. Preserve1A/1B and baseline
defaults;FLUX remains visibly access-blocked,not a callable placeholder.

Owner authorizes PHASE1C-003:execute LaMa and PowerPaint v2-1 in separate
environments,on matched real inputs and radius20masks,measure actual VRAM/time,
and expose viable models in1C after quality review. Preserve1A/1B,existing
environments and historical outputs. No other surveyed model or training implied.

Owner authorizes PHASE1C-001: separate single-image DINO/SAM2.1 instance selection
and selected-mask SD1.5/ControlNet inpainting page. Reuse verified isolated
defurnishing runtime;no3D required. Inspect actual masks/results;recognition is
not guaranteed exhaustive. Preserve1A/1B and default historical pilot behavior.

Owner authorizes PHASE1A-002 (2026-12-14): manual procedural furniture catalog,
drag/drop placement,position/rotation/dimensions/color/delete and JSON/GLB storage
inside1A. This explicitly resumes scoped editor development after the slide
handoff pause;model experiments and1B pipelines remain unchanged. These are
user-designed assets,not detected furniture or reconstructed evidence.

The owner authorizes PHASE1A-001 (2026-12-13): a Three.js manual rectangular
room editor with user-entered dimensions, door/window openings and columns,
CRUD, orbit/zoom/pan and editable JSON/GLB exports. Preserve existing AI
reconstruction/Lab pipelines for Phase1B. Manual geometry is user-defined,
never observed reconstruction or calibrated measurement. Reference photos do
not automatically determine dimensions or structure in1A. No mobile deployment.

The owner authorizes PHASE1B-001: a separate page/tab using existing real
single/multi-image pipelines to propose visible room structure, retain unknown
values and transfer an explicitly user-reviewed room into the 1A editor. Keep
manual1A available alongside1B and never overwrite its draft on transfer. Preserve
observed model predictions, inferred plane envelopes and user decisions distinctly.

Owner correction, 2026-12-14 (ADR-0012): the intended Phase1B is photographs of
a furnished room -> 3D reconstruction -> remove movable contents -> empty
architectural room. The existing proposal/review helper does NOT meet this target.
Retain walls/floor/ceiling/openings/structural columns; distinguish observed
support, inferred occlusion completion and user corrections. Never claim hidden
geometry or dimensions as measured. Preserve raw reconstruction and independent1A.
Current request authorizes scope analysis/documentation, not installation of a
new segmentation/inpainting architecture. Survey missing modules before selection.

The owner further clarified that1B must automatically complete the empty3D room,
including learned appearance/occlusion completion; the simple-material shell is
not the requested final milestone. PHASE1B-002 authorizes pretrained code/weights/
license/8GB feasibility survey and an integration proposal. Keep1A unchanged.
See research/survey/PHASE1B_PRETRAINED.md: source availability and HEAD checks do
not prove GPU execution. Proposed components are not installed/approved by survey.

Owner accepts the proposed core stack for PHASE1B-003: isolated pretrained
SegFormer-B2,GroundingDINO-Tiny,SAM2.1-Tiny,SD1.5-inpainting plus one Canny
ControlNet GPU feasibility runs, actual memory/timing and conditional1B integration
if viable. Preserve1A and all baseline runtimes. This explicit instruction
supersedes the survey-only restriction for these components, not new training.

Owner now authorizes a separate MVInpainter-F pretrained pilot (PHASE1B-004),
actual RTX4060 memory/time and matched-view comparison with prior results.
Assess incremental improvement as well as limitations; full-room completion is
not the only useful research result. Keep1A and baseline environments unchanged.
No training or automatic promotion of a partial image result to verified3D.

- Follow `docs/GIT_WORKFLOW.md`. One task per branch; one writer per branch.
  Machine labels describe execution capability, not separate long-lived forks.
- Never work directly on `main` after bootstrap. Do not force-push a branch
  used by the other machine. Handoff transfers write ownership explicitly.
- Update dependency declarations and matching platform/component lockfiles
  together, on one owning branch. Do not regenerate another OS's lock blindly.
- Keep paths relative and case-consistent; use `pathlib` in Python. Do not
  introduce drive letters, usernames, symlinks, or case-only filenames into
  shared configuration. Honor `.gitattributes` and `.editorconfig`.
- Windows owns CUDA/GPU measurements and Android Emulator verification.
  macOS owns Xcode, iOS signing, and physical iPhone 16 Pro Max verification.
  CPU tooling checks on either machine do not prove GPU or phone compatibility.
- Store binaries outside Git; commit immutable manifests, small summaries, and
  reproducibility metadata. Follow `docs/ARTIFACTS.md`. Never fabricate uploads,
  checksums, tests, hardware measurements, or remote configuration.
- Use OS credential storage/environment injection; never commit credentials,
  room datasets, checkpoints, native signing material, or generated build state.
  `.gitignore` does not protect files already tracked or old Git history.
- Keep PRs small. Agree task boundaries first if editing the same files as the
  other agent. Shared memory conflicts require semantic reconciliation; never
  use `ours`, `theirs`, or a union merge driver to discard context silently.
- Run relevant checks and capture exact commands and results. Failed checks and
  checks not run must stay visible. Infrastructure CI is not a product build.

## Required task completion or handoff

Before calling a task complete, or stopping with partial work:

1. Update `TODO.md`: owner, status, remaining acceptance criteria and next task.
2. Update `PROGRESS.md`: current state, changes, tests and results, unresolved
   issues and immediate next action. Keep historical details in handoff records.
3. Create `docs/handoffs/<task-id>-<machine>-<sequence>.md` from
   `docs/templates/HANDOFF.md`. Include branch, base commit, changed files,
   exact test commands/results, environment, blockers, artifact references and
   the exact resume steps. Use unique names so concurrent work does not collide.
4. Update `PROJECT_CONTEXT.md` if facts/scope/interfaces changed. Add an ADR in
   `DECISIONS.md` if a durable decision changed. Do not rewrite old decisions as
   if the new conclusion had always applied.
5. Run `python scripts/check_repo.py`,
   `python -m unittest discover -s tests -v`, and `git diff --check`.
   After staging explicit task paths run `python scripts/check_repo.py --staged`.
6. Commit code and memory updates together. Push when a configured remote and
   authorization are available; record the actual remote/branch state. A local
   commit is not a cross-machine handoff. The recipient must be able to fetch
   the branch. Refer to its final commit in the PR/handoff message, not inside
   the same commit (which would be self-referential).

Never mark `done` solely because time ended or because another OS is needed.
Use `in_progress`, `blocked`, or `ready_for_handoff` with a concrete next step.
