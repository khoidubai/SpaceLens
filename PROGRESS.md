# Progress

## Current state — 2026-12-06 (Asia/Taipei)

PHASE1-001 is complete: the pretrained MoGe-2 baseline and experimental partial
room pipeline were implemented, executed and tested on Windows. Source branch
`feat/windows/phase1-moge2` is published. Binary artifacts remain local, ignored
and checksummed; no remote CI, mobile deployment or metric-accuracy result is claimed.

## Updates

- MULTIVIEW-001 in progress on feat/windows/phase1-multiview, base cb2da93.
  Official source/Apache V1 checkpoint pinned, separate environment preparation
  in progress; real MapAnything execution still pending. Two genuine official
  Desk photos are local and checksummed. Open3D Redwood livingroom sample was
  rejected as synthetic, not counted as real-world evidence. Owner photos later.
  Cases, dual web modes, pose exports and measured comparison routes implemented.
  Four actual Quick Scan cases pass live artifact/ZIP integrity checks; 35 CPU/API
  tests and JS syntax pass. Browser Quick Scan generation, full/LOD/pointcloud,
  keyboard pan and reset verified; MapAnything GPU/browser checks remain pending.

- VISUAL-001 in progress on feat/windows/phase1-visual-demo (base b7d8826).
  FastAPI loopback service, isolated real GPU jobs, original-photo upload,
  locally cached Three.js viewer, partial room display and actual exports are
  implemented. 33 CPU/API tests PASS outside the sandbox; JS syntax check PASS.
  Sandbox asyncio socketpair initialization was diagnosed as the reason for the
  initial TestClient hang. Live CUDA/API and Windows browser E2E remain pending.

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
