# PHASE1-001 — executed baseline and partial room handoff

- Date: 2026-12-06, Asia/Taipei.
- Status: done for the Windows Phase 1 implementation; separate Mac work remains.
- Writer: windows/codex; branch: feat/windows/phase1-moge2; base: bc55a57.
- Baseline source commit: af16df6907f0c20458a855da345414889c5483a7.
- Final room/LOD source commit: 3a3e5fdfb17b0f9c9151d48556d9b07fac952d42.
- Remote: task branch was pushed and verified at 3a3e5fd; the final result/context
  commit is supplied by the final handoff message. Main is unchanged.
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

Clean-source room estimation (3a3e5fd) ran in 0.044955 s, returning partial
geometry with 2 wall candidates and null dimensions. Run 003 at the same clean
source executed --target-faces 20000: 19,999 triangles, 10,636 vertices,
411,180-byte GLB, 0.651468 s inference and 3.024352 s total including checkpoint
hash verification. Arrays match run 001 exactly; actual export verification PASS.

Local `artifacts/spacelens-phase1-viewer.zip` uses the simplified run, is 917,711
bytes, and passed archive CRC plus per-file hash roundtrip. SHA-256:
`2249e29523a7318be031baa688df61c83e48f63f70a673e2e09eea29eb5d6b07`.
The tracked index is research/experiments/moge2-houseindoor-001/viewer-bundle.manifest.json.
The ZIP/binary payloads have NOT been uploaded. A private transfer and consumer
verification are still required; Git alone does not transfer these artifacts.
All required output files exist in artifacts/moge2-houseindoor-001/ and the LOD
run directory. Small measurements/metadata are tracked under the experiment folder.
Remote CI remains unobserved; no external artifact store or mobile deployment
was configured. Tests: 27 PASS in the runtime; no real OOM was induced.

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

Final execution commands beyond the experiment's first two runs:

```powershell
.\.venv-moge2\Scripts\python.exe scripts/estimate_room.py --reconstruction artifacts/moge2-houseindoor-001 --assume-upright
.\.venv-moge2\Scripts\python.exe scripts/verify_reconstruction.py --reconstruction artifacts/moge2-houseindoor-001 --repeat artifacts/moge2-houseindoor-002
.\.venv-moge2\Scripts\python.exe scripts/reconstruct.py --input data/samples/01_HouseIndoor.jpg --output artifacts/moge2-houseindoor-003-simplified --target-faces 20000
.\.venv-moge2\Scripts\python.exe scripts/estimate_room.py --reconstruction artifacts/moge2-houseindoor-003-simplified --assume-upright
.\.venv-moge2\Scripts\python.exe scripts/verify_reconstruction.py --reconstruction artifacts/moge2-houseindoor-003-simplified --repeat artifacts/moge2-houseindoor-001
python scripts/package_viewer_handoff.py --reconstruction artifacts/moge2-houseindoor-003-simplified --output artifacts/spacelens-phase1-viewer.zip
```
