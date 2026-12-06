# PHASE1-001 — executed baseline and partial room handoff

- Date: 2026-12-06, Asia/Taipei.
- Status: in_progress pending final clean-source rerun and publication.
- Writer: windows/codex; branch: feat/windows/phase1-moge2; base: bc55a57.
- Baseline source commit: af16df6907f0c20458a855da345414889c5483a7.
- Next owner: macos/codex after explicit publication and ownership transfer.

## Completed and validated

Read the scoped model review, docs/PHASE1.md and
research/experiments/MOGE2_HOUSEINDOOR_001.md. Official MoGe-2 weights and indoor
sample were verified; two GPU runs succeeded with identical arrays. PLY/GLB
roundtrip, coordinate/scale consistency and deterministic output were checked.
The first run measured 0.646 s inference, 4.097 s total, 1,191,056,384 bytes peak
allocated VRAM; 390,952 points, 189,916 triangles, 3,837,344-byte GLB. These are
measured sample-run values, not benchmark/accuracy claims.

Experimental RANSAC plane fitting and room schema are implemented after the
baseline succeeded. Initial execution found two wall candidates, no accepted
floor/ceiling; dimensions remain null with a partial validity flag. Upright pose
is an explicit unverified assumption. Calibration diagnostic functions are tested
but not applied without a measured reference or confirmed floor.

27 tests pass in .venv-moge2; pip check passed. Tests cover required bad input,
missing weights, invalid depth, export, axes/units, OOM control flow, repeatable
geometry and partial-room/schema/calibration behavior. The artifact overview was
visually inspected. No OOM, training, alternative model inference, mobile build,
Unity implementation or real dimension ground truth was observed/claimed.

## Finalization and remaining work

The current checkpoint adds room/source provenance, pinned schema dependencies,
local bundle packaging and reusable verification commands. Final clean-source
estimator run, simplified GLB execution and bundle hash recording follow before
marking this task done. Remote CI remains unobserved; external artifact storage
has not been configured. Raw payloads are local only; source/context will be
published on the task branch, not merged directly into main.

## macOS resume procedure

1. Fetch the published task branch and verify its final commit from the handoff
   message. Read AGENTS.md and the root context files, then docs/PHASE1.md.
2. Keep the Windows CUDA environment on Windows. For CPU geometry tests create
   a Python 3.12 environment and install environments/requirements-geometry.lock.
3. Obtain the local viewer ZIP through the agreed private transfer channel and
   verify its recorded archive/file SHA-256 values. A Git clone contains source
   and small metadata only, not GLBs/checkpoints or binary run outputs.
4. Inspect camera.json and room.json: glTF is RH Y-up/Z-backward in meters,
   source camera origin; raw point arrays are OpenCV RH Y-down/Z-forward. Verify
   Unity importer's handedness conversion and winding before applying transforms.
5. Treat scene.glb as visible surface geometry and room plane envelopes as
   unverified inferred candidates. Do not make complete-room/dimension claims.
6. Claim a separate integration task/branch and record Mac tests. Xcode/iPhone
   deployment and Phase 2-5 work require their own explicit task scope.
