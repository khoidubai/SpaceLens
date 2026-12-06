# MULTIVIEW-001 — Phase 1 multi-view integration

- Date/time and timezone: 2026-12-06, Asia/Taipei.
- Status: in_progress; writer windows/codex.
- Branch/base: feat/windows/phase1-multiview, base visual checkpoint cb2da93.
- Remote: source publication pending final checks; main unchanged.
- Ownership: Windows retains task ownership until actual MapAnything GPU and
  browser validation. macOS must read this handoff and root memory after fetching.

## Implemented

Official MapAnything Apache V1 source/checkpoint pins, separate NumPy 2.x runtime,
strict local adapter, bounded memory-efficient 2–4 view inference and recorded
OOM resolution fallback. Per-view camera/depth arrays, rigid pose-aligned cloud,
observed full/LOD GLB, partial room and checksum ZIP. Existing MoGe baseline stays
intact. Web modes, multiple uploads, durable cases/run history, failed runs and
actual compute comparison table extend the existing local FastAPI/Three.js app.

## Evidence so far

- Doctor PASS outside sandbox; original MoGe environment `pip check` PASS.
- `.venv-moge2/Scripts/python.exe -m unittest discover -s tests -v`: 35 PASS.
- JS syntax check using local Node `--check`: PASS.
- Live Quick Scan cases house/office/restaurant/official Desk: actual GPU, all
  geometry/depth formats and downloaded ZIP CRC/SHA verified. Ignored reports
  artifacts/experiments/phase1-quick-cases-001.json and 002.json.
- Browser Quick Scan Office job 4e0093fd5b824efbaf11b4bff18d794c: real Generate,
  180,608 full triangles, 19,999 LOD triangles, 377,887 rendered PLY points. Keyboard
  pan changed target, Reset restored it. Original baseline orbit/zoom also tested.
- Two official paired Desk photos inspected: actual office photographs with
  overlapping window/chair/desk. Source hashes in manifests/official-desk-case.json.
  The downloaded Open3D Redwood livingroom sample is synthetic and excluded.
- MapAnything weights/dependencies are still downloading; no GPU inference result
  or memory feasibility is claimed yet. Initial resolver conflict was rerun-sdk
  0.24.1 requiring NumPy >=2; isolated profile now pins NumPy 2.1.3. Downloads were
  resumed; final checkpoint SHA verification is required before execution.

## Resume and complete

1. Finish scripts/prepare_mapanything.py; check ignored artifacts/mapanything-prepare.log.
   Finish isolated pip install; log artifacts/mapanything-install.log. Never install
   MapAnything dependencies into .venv-moge2.
2. Smoke import official source, pip check, freeze full Windows lock. Execute actual
   paired Desk inference, verify_multiview.py, lower-resolution retry only on real
   CUDA OOM. Record original failure logs and actual attempts.
3. `scripts/run_demo_cases.py --cases official-desk --modes multi --report <fresh>`
   and `scripts/test_multiview_e2e.py --report <fresh>` against live port 8765.
4. Browser reload after checkpoint is ready; Generate Multi-View, inspect both
   depths, GLB/LOD/PLY, camera controls and exports. Do not infer UI success from
   API-only tests. Update qualitative limits and actual measurement report.
5. Update all root memory, README and this handoff; run repo/staged guards and
   relevant tests; commit/push branch and verify remote tip. Leave localhost server
   running for the user; .cache/visual-demo/server.json records launch PID. Verify
   owned actual process command before stopping/restarting. No public deployment.

## Limits

No ground-truth accuracy, complete room dimensions, multi-view support percentage,
cross-hardware stability, macOS/Unity/mobile build or remote CI result is claimed.
Owner photos are optional later input, not a blocker for official-sample E2E.
Binary artifacts are local/ignored; private external artifact transfer still needs
its existing ARTIFACT-001 decision and checksum roundtrip. See docs/MULTIVIEW.md.
