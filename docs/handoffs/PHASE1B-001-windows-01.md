# PHASE1B-001 — Separate reconstruction proposals and reviewed editor copies

- Date: 2026-12-13 Asia/Taipei. Status: done. Writer: windows/codex.
- Branch: feat/windows/phase1b-room-proposals.
- Base: a1ee823f2bf1cbccd5fb4124770d4d94ac31fc79.
- Resume reference: final pushed branch tip supplied with handoff, not embedded
  as a self-reference in this commit.
- Remote: origin private SpaceLens; task branch pushed and tip verified.
- Source checkout: existing `%USERPROFILE%/.codex/worktrees/phase1a/SpaceLens`,
  clean1A base switched to a separate task branch. Original checkout/PPTX edits
  untouched. No additional model/runtime environment or checkpoint changes.
- Next writer: create a new task branch before editing. Windows owns running
  GPU service; macOS viewer/import checks require explicit artifact transfer.

## Goal and changes

Owner requested actual one/multiple-image reconstruction to propose room
structure for correction in1A, retaining manual1A in another tab for professor
comparison. Main manual page stays `/`; new page `/phase1b`; raw demo and Lab
remain `/reconstruction` and `/lab`. Two original comparison tabs remain open.

New proposals.py adapts actual completed results via existing normalizer. Bounded
image-ID submissions delegate to original generate/worker profiles, with added
duplicate-byte protection. No weights, ML worker or dependency changes. New
phase1b UI reuses existing Three.js/Lab viewer and cached assets; displays real
RGB/depth/GLB/PLY and inferred plane outlines, role assignment, unknown dimensions,
manual review, durable history and resume of an active job ID.

New room-proposal contract records unverified model evidence. Width/length/
height/thickness stay null/blank. Near-parallel separation is offered only after
explicit opposing-role assignment, within editor limits and supported scale;
acceptance requires acknowledgment of uncalibrated scale. No bbox dimension or
hidden structure is fabricated. Automatic openings/columns remain unsupported.

A review requires explicit dimensions/thickness and rectangular-shell approval.
It creates an immutable parametric document and `/room-editor?review=<id>` URL.
The1A editor uses a separate key for each reviewed copy, keeps original decisions/
source planes in JSON/GLB, and records subsequent dimension overrides. Manual1A
storage and its existing page/undo state are never touched by transfer. Source
reconstruction and editor geometry are explicitly **not spatially registered**.
No new claim of calibrated dimensions, architectural semantics or accuracy.

Changed areas: visual_demo app/model_bridge/new proposals API; new static
phase1b directory; small1A navigation/transfer/audit additions; contracts;
tests/E2E/verifier; root memory and docs/PHASE1B.md. Original observed partial
room schema and manual parametric contract remain compatible.

## Validation

Windows11, Python3.12.10, Node24.24.0, RTX4060 Laptop8GB, existing MoGe/MapAnything
runtime locks and pinned Three.js0.180.0. CPU/API/loopback/GPU commands run outside
Windows sandbox because sandbox socketpair initialization blocked earlier work.
Existing Starlette/httpx deprecation warning is nonfatal; no dependency churn.

Commands (use existing .venv-moge2 interpreter when source worktree has no own
demo environment):

```powershell
python scripts/doctor.py
python -m unittest discover -s tests -v
node --test tests/phase1a-model.test.mjs
node --check services/api/visual_demo/static/phase1b/app.js
node --check services/api/visual_demo/static/phase1b/viewer.js
node --check services/api/visual_demo/static/phase1b/strings.js
node --check services/api/visual_demo/static/room-editor/app.js
python scripts/test_phase1b_e2e.py --input-root "<original-checkout>" --report artifacts/phase1b/e2e-01.json
python scripts/verify_phase1a_exports.py --json artifacts/phase1b/reviewed-export-01/room.json --glb artifacts/phase1b/reviewed-export-01/room.glb --report artifacts/phase1b/reviewed-export-validation-01.json
python scripts/check_repo.py
git diff --check
python scripts/check_repo.py --staged
```

52 Python tests,10 Node tests, syntax/doctor/repository/whitespace checks PASS.
Fresh report paths required on rerun. Contract checks cover unknown preservation,
coordinate conversion, invalid/duplicate roles, false parallel fragments, relative
scale, incomplete review rejection, explicit estimate acceptance,1A storage-key
isolation and user overrides. Actual duplicate content under distinct upload IDs
was separately rejected422 before inference; final E2E script includes this check.

Four actual GPU executions used genuine official paired Desk photographs with
existing pinned provenance, no private owner capture or ground truth:

| Entry | Mode / run ID | Planes | Inference s | Worker total s | Peak allocated bytes |
| --- | --- | --- | ---: | ---: | ---: |
| API | Quick /0a4aec6b95a64b8e9899e6a0535f391d |1|0.976890|9.902349|1188314112|
| API | Multi /fb0fc86625c2447fae98511fd4529e71 |2|1.375119|29.757063|3741598720|
| Browser | Multi /0488216acbed442b972f5f125e220d37 |2|1.031301|13.846506|3741598720|
| Browser upload | Quick /f5d9b4c5d02146ff8b5de58cf6db38f3 |1|0.571744|6.839081|1188314112|

Individual functional runs, differing warm/cold conditions; not a controlled
ranking or clean-source reproducibility claim. Source workers still execute
from the explicit original data/runtime checkout and record its actual provenance.
Actual GLB/PLY/depth/room source checks passed. Raw room evidence unchanged after
review. Complete dimensions/thickness remained null in all immutable proposals.

Actual browser checks: separate tab creation; single upload and multi-case
Generate buttons; model mesh/depth,373002-point PLY, outlines, missing-value and
duplicate-role rejection; EN/VI/history/reload. Source changes now clear old
geometry and identify the ready proposal ID, avoiding stale output attribution.

Browser Multi proposal c7c080bcacf4499e84df991a0dff3596 created review
7443177d175645019d808b7002257251. Operator entered6×5×3m/0.15m, opened the actual
new-tab1A link, changed width to6.2m and added a manual door. Original6m decision
retained with6.2m user override. Reviewed copy reload preserved edits. Original
manual1A JSON remained byte-identical, including a separately opened fresh manual
page, while its initial tab/undo history stayed open and unchanged.

Actual downloads copied to ignored artifacts/phase1b/reviewed-export-01:

- room.json9561bytes, SHA25600c7a466aaa611177d48ea37f8498c97809174bcd200966c27546fe73a82afde.
- room.glb34488bytes, SHA2560080ade42f3ead2421102c058e1971fe7cf1dfe85ab639168716af000fb05297.

Independent verifier PASS: JSON Schema, source audit/decisions/overrides equality
in GLB, complete shell, actual door opening, helper exclusion and expected geometry.
The fixture dimensions were entered by the test operator, not predicted from
photos. Small summary: research/experiments/phase1b-001/validation.json. No binary
payloads/room images/weights committed. Raw jobs and proposals/reviews live in
the original data root; local command/export reports live in the source worktree.

## Remaining work and limitations

Requested conservative proposal/review workflow complete. Candidate planes can
be furniture or fragments; role assignment is a user decision, not verified
semantic ground truth. No automatic doors/windows/columns or complete-room
dimension guarantee. Relative models cannot supply meters. Raw/editor spatial
alignment remains unestablished; hidden boundaries are user-approved completion.
Only official Desk1/2-view functional evidence here; no owner capture accuracy,
4-view reliability, Mac/iOS/mobile/Unity build or observed GitHub CI result.
Artifact sharing still requires ARTIFACT-001 transfer/checksum verification.

## Resume steps

1. Read shared memory, fetch origin/feat/windows/phase1b-room-proposals and
   create a new task branch. Do not modify the owner's dirty original PPTX.
2. Keep manual1A at http://127.0.0.1:8765/ and1B at /phase1b in separate tabs.
   After reboot, launch existing .venv-moge2 Python from the source checkout with
   `scripts/serve_visual_demo.py --data-root "<original-checkout>" --port8765`.
   Prepare Three cache if absent. PID/log paths are .cache/visual-demo/server.json
   and artifacts/phase1b/server.*.log. Verify ownership before stopping processes.
   Do not run two inference services against one data root.
3. In1B choose/upload actual same-room photos, Analyze & propose, inspect source
   geometry and candidate planes. Unknown fields stay blank. Assign roles only
   when supported; enter measurements or explicitly accept supported estimates.
4. Save review, open its new1A copy, edit and export JSON/GLB. Reopen the manual
   main page and confirm it is unchanged. A review URL requires its durable server
   record; Git alone does not transfer local data, models or review records.
5. Use fresh report filenames for E2E/verifier. Transfer actual artifacts privately
   and check hashes before macOS import. No Windows CUDA lock is Mac evidence.
6. Next PHASE1B-002: owner reference/gravity captures, semantic plane validation,
   explicit source-to-editor registration and survey before adding any new
   automatic structural-object detector or making complete-room accuracy claims.
