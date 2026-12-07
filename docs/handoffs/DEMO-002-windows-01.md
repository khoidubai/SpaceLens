# DEMO-002 — Main demo model selector and English/Vietnamese

- Date: 2026-12-07 Asia/Taipei. Status: done. Writer: windows/codex.
- Branch: feat/windows/demo-model-language.
- Base: 0001d6164e6afd0d84a820d166b537b05cd839d5.
- Resume reference: final commit supplied by pushed branch tip, not local chat.
- Remote: origin private SpaceLens; task branch pushed and tip verified at handoff.
- Next writer: macos/codex may fetch for read-only/artifact/viewer checks; claim
  a new branch before edits. Windows GPU inference evidence only.

## Goal and changes

Owner requested main-page model choice and a top-corner language control.
Changed services/api/visual_demo app.py, new model_bridge.py, static index/app/
language/styles; lab/manager.py accepts explicit3-image subsets (no silent
truncation of 2–4 inputs). Added main API boundary test and actual GPU E2E script.
Shared memory and docs/VISUAL_DEMO.md describe contracts/profiles/scopes.
Temporary Office owner/lock artifacts are ignored in .gitignore. The first
working-tree guard could not read the open PowerPoint lock; after this exclusion
the guard passed203 tracked/unignored files. No presentation was closed/changed.

Registry filters compatible single/multi models; six available Quick models,
five Multi models. Omega remains disabled. Original MoGe Quick/MapAnything
Multi routes/profiles preserved. Additional selections create a durable Lab
experiment from the actual ordered input IDs; raw/refined outputs normalize to
the original viewer. Completed main Lab runs merge with baseline history.
Scale and missing room dimensions stay honest. All GPU work uses existing gate.
Main Lab defaults280px/registry precision/confidence0/20k target; use advanced
Lab for other explicit profiles. No dependency/checkpoint changes.

EN/VI button persists localStorage preference and translates dynamic UI status,
labels/hints/accessibility text without modifying raw JSON, geometry or model
selection. `/lab` localization is outside this request. Pre-existing user edits
to the presentation PPTX and its open-PowerPoint lock file were left untouched
and excluded from staging. Checkout therefore contains unrelated dirty files.

## Validation

Windows11; Python3.12.10; RTX4060 Laptop8188MiB; existing isolated runtimes.

Commands (all PASS):

```powershell
.\.venv-moge2\Scripts\python.exe scripts/doctor.py
node --check services/api/visual_demo/static/app.js
node --check services/api/visual_demo/static/language.js
.\.venv-moge2\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-moge2\Scripts\python.exe scripts/test_demo_models_e2e.py --verify-id EXP-20261207-055816-908ea72c --model pi3x --mode quick --report artifacts/demo-model-language/e2e-01.json
.\.venv-moge2\Scripts\python.exe scripts/test_multiview_e2e.py --report artifacts/demo-model-language/baseline-regression-01.json
.\.venv-moge2\Scripts\python.exe scripts/check_repo.py
git diff --check
.\.venv-moge2\Scripts\python.exe scripts/check_repo.py --staged
```

44 tests PASS. API/TestClient/GPU/loopback tests executed outside the Windows
sandbox because sandbox socketpair/loopback initialization blocks the tests.
Existing Starlette/httpx deprecation warning has no failure; no dependency churn.

Actual browser Generate: DA3 Base, official2-view Desk, experiment
EXP-20261207-055816-908ea72c. Inference1.791292s, total8.231208s,
allocator peak900,967,936bytes;117,600 points,51,576 raw triangles,
rawGLB1,064,236bytes. Viewer rendered full mesh,20,000 simplified triangles,
117,600 PLY points; actual per-view depth and exports available. EN/VI switching
during inference/after completion and persisted English reload passed; returned
the page to Vietnamese. Reload/history restored model identity without inference.

Actual Pi3X one-view API: EXP-20261207-060058-663c58e9;3.635551s inference,
34.073725s total,6,028,887,552bytes peak. Both experiments' GLB/PLY/PNG/NPZ magic,
all per-view depth PNGs, camera-pose JSON, identical room JSON and ZIP CRC passed.
Original MoGe7faf4b58948243f88eefe8eedc5d887e and MapAnything
a63b0a249e3a4fd492077f64dfde9b55 completed real upload-to-export regression.
Evidence: research/experiments/demo-002/validation.json; binaries remain ignored
under artifacts/benchmarks and artifacts/visual-demo/jobs. Source hash snapshot
labels working-tree execution; this is a functional check, not a clean-source
benchmark or controlled timing/geometry-quality ranking.

## Remaining work and blockers

No blocker for requested UI features. Official sample inputs only, no owner
capture/ground truth/calibrated dimensions. DA3 relative scale is preserved;
unsupported semantic surface fields show N/A; raw room JSON unchanged. Three
views, macOS/iOS and larger profiles were not measured in this task. Omega/Loop
blockers unchanged. Main legacy comparison table remains baseline-only; use Lab
for broader model benchmark comparisons, main history/metrics for current runs.

## Resume steps

1. Read root memory, fetch origin, inspect dirty files, then create a new task
   branch from origin/feat/windows/demo-model-language. Never overwrite PPTX edits.
2. On this Windows machine open http://127.0.0.1:8765/ (server kept running).
   If stopped, run .venv-moge2/Scripts/python.exe scripts/serve_visual_demo.py
   --port8765. Check /api/health and /api/lab/models; model availability requires
   local verified weights/runtime/smoke records. Git does not transfer binaries.
3. Choose Multi-View, official Desk case, Model then Generate. Select DA3/Pi3X
   for new bridge; MapAnything retains baseline518px settings. Inspect raw/
   simplified/PLY, both RGB/depth views, actual metrics and exportZIP. Change
   EN/VI in the header; reload verifies persistence. Use fresh report filenames.
4. macOS must transfer/checksum actual artifacts under ARTIFACT-001 before viewer
   imports; Windows CUDA environments are not macOS compatibility evidence.
5. Next research: owner overlapping captures with gravity/measured reference,
   then broader multi-view/parametric evaluation per existing scope gates.
