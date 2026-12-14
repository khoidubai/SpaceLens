# SCOPE-001 — Correct Phase1B target after owner feedback

- Date/time and timezone: 2026-12-14, Asia/Taipei.
- Status: done (scope analysis only); corrected PHASE1B-001 ready_for_handoff.
- Writer: windows/codex.
- Branch: docs/windows/phase1b-corrected-scope.
- Base commit: 50a7406808743af4e499799a81adc3658fdc43e8.
- Resume reference: final commit is supplied by the pushed branch tip.
- Remote state: origin fetched; base published. Final branch publication is
  verified after commit and reported with its resulting commit hash.
- Next writer: unassigned; create/claim an implementation-survey branch first.

## Goal and changes

Owner corrected1B: phone photos of a furnished room, potentially four viewpoints,
actual reconstruction, removal of movable contents, empty architectural3D room.
Existing plane-proposal/manual-shell workflow is not acceptance of that goal.
Retain it as supporting infrastructure, preserve manual1A and all raw pipelines.

Changed AGENTS.md, PROJECT_CONTEXT.md, PROGRESS.md, TODO.md, DECISIONS.md,
README.md and docs/PHASE1B.md plus this handoff. ADR-0012 supersedes the intended
scope of ADR-0011 without deleting its historical implementation/test evidence.
No code, UI, dependency, checkpoint, dataset, server or user draft changed.

Required missing modules: semantic architecture/content separation, consistent
multi-view masks/3D removal, architecture fitting/registration and occlusion
handling. Other views can provide observed background; unseen completion is
inferred and must remain reviewable. Metric dimensions need evidence. A proposed
first target is editable architectural geometry with simple materials; no promise
of photorealistic texture/shadow completion or automatic calibrated dimensions.

## Validation

Windows, existing Python3.12.10 MoGe environment; source in managed phase1a
worktree, original checkout/PPTX edits preserved. Remote fetched at session start.
Exact commands use the prepared `.venv-moge2/Scripts/python.exe` interpreter
from the original checkout when no environment is present in this worktree:

- `python scripts/doctor.py`: PASS, Windows11/AMD64, Python3.12.10;
  infrastructure checks only, no GPU/device/remote assertion.
- `python scripts/check_repo.py`: PASS,229 tracked/unignored files.
- `python -m unittest discover -s tests -v`: PASS,52 tests. Existing nonfatal
  Starlette/httpx TestClient deprecation warning remains.
- `git diff --check`: PASS.
- `python scripts/check_repo.py --staged`: PASS,8 explicit documentation files.
- `git diff --cached --check`: PASS.

No GPU inference/browser rerun: documentation-only correction, unchanged runtime.
Historical52 Python/10Node and GPU helper tests are not evidence that furniture
removal or hidden-surface completion works. No corrected-pipeline accuracy,
runtime, VRAM or exported-result claim is made.

## Remaining work and blockers

Corrected1B is not implemented. Need an evidence-based survey and implementation
plan for missing modules before new architecture/dependency selection. No owner
same-room reference capture is available yet. Four photos alone cannot guarantee
coverage or feasible memory use. Built-in/ambiguous contents require a policy and
review; never remove structural columns as furniture.

## Resume steps

1. Fetch origin, read current root memory, ADR-0012 and docs/PHASE1B.md. Inspect
   status and preserve other writers' work; claim PHASE1B-002 on a new branch.
2. Survey compatible semantic/3D removal and structural-completion approaches:
   official source, license, weight access, dependencies,8GB feasibility and
   observed/inferred provenance. Do not silently install a new architecture.
3. Plan real-scene comparison: raw furnished3D versus cleared architectural3D,
   orbit inspection, retained architecture, removed content, explicit holes or
   inferred completion, user corrections and editable JSON/GLB export.
4. Keep1A independent. Reuse current real inference/storage/viewers where useful;
   do not count manual dimensions plus a generic box as automatic room removal.
