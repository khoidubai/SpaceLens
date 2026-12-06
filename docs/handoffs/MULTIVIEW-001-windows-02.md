# MULTIVIEW-001 — executed multi-view and visual demo handoff

- Date/time and timezone: 2026-12-06, Asia/Taipei.
- Status: done for the requested Phase 1 pilot; writer windows/codex.
- Branch/base: feat/windows/phase1-multiview, base visual checkpoint cb2da93;
  original MoGe baseline history through b7d8826 is preserved.
- Remote: source checkpoint c4680443d0c01edd8483852d1bd4660ab91f44f0 was pushed
  and verified on origin. Final UI/evidence/context commits follow; use the final
  fetched branch tip supplied with the completion message, not an older checkpoint.
- Ownership: Windows finished this task. macOS may claim MAC-001 on a new branch
  based on the final tip; do not write concurrently to the Windows handoff branch.

## Result

Local http://127.0.0.1:8765/ is running, intentionally retained for the owner.
Quick Scan uses actual MoGe-2; Multi-View Scan uses actual official MapAnything
Apache V1 in a separate environment. Upload 1 or 2–4 images respectively, save a
named case, inspect original RGB/per-view depth/full mesh/LOD/pointcloud, camera
controls, measured comparison/history/partial room JSON and checksum exports.
The upload E2E uses original official photographs and verifies unchanged bytes.

Source/config/environment locations: configs/mapanything.json, configs/test_cases.json,
ml/reconstruction/mapanything.py, scripts/reconstruct_multiview.py,
services/api/visual_demo/, environments/windows/mapanything/{requirements.in,requirements.lock}.
Setup and geometry details: docs/MULTIVIEW.md and docs/VISUAL_DEMO.md.

MapAnything source 3d10cf7..., official Apache V1 weights 59bcb2c..., official
DINOv2 constructor code 7764ea0... are pinned. No new encoder weights are fetched:
the adapter routes UniCeption's exact torch.hub constructor to pinned local code,
then uses strict safetensors.load_model to restore shared aliases. This matches
the official HF loader's treatment of shared tensors. Unknown loads/mismatched
weights fail. No architecture/random-weight fallback or vendor source edit.

## Executed evidence

Hardware: RTX 4060 Laptop 8,188 MiB / i9-14900HX / Windows 11 / Python 3.12.10 /
torch 2.7.1+cu128. Original `.venv-moge2` and lock preserved; MapAnything owns
`.venv-mapanything` with NumPy 2.1.3. Both `pip check` commands pass.

Three real MapAnything two-view runs at long edge 518 / minibatch 1 / bf16:

| Job | Inference s | Worker total s | Role |
| --- | ---: | ---: | --- |
| aab1e7a0e81d4fbfa445d415e17c8fbd | 1.765304 | 26.901509 | Official preset case |
| 58f44de12cae42bb87f79fe058589d7b | 1.663934 | 26.004281 | Multi-image upload E2E |
| 1aed3d188898423b9d65ba10aeb44a53 | 1.554 (rounded) | 19.820 (rounded) | Browser Generate |

All: 373,002 points, 176,850 full triangles, 19,999 LOD triangles, 3,609,748-byte
full GLB / 418,024-byte LOD GLB, peak allocated 3,741,598,720 bytes. No OOM;
the lower-resolution retry is not an observed OOM result. Same-GPU raw per-view
arrays matched exactly across these three runs. Four real single-image cases
(house, office, restaurant, Desk) passed; timings/quality caveats are in
research/experiments/PHASE1_MULTIVIEW_001.md and its small JSON evidence directory.

Actual commands/checks:

```powershell
.\.venv-tools\Scripts\python.exe scripts/doctor.py
.\.venv-moge2\Scripts\python.exe -m pip check
.\.venv-mapanything\Scripts\python.exe -m pip check
.\.venv-moge2\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-mapanything\Scripts\python.exe scripts/verify_multiview.py artifacts/visual-demo/jobs/aab1e7a0e81d4fbfa445d415e17c8fbd/full
.\.venv-moge2\Scripts\python.exe scripts/run_demo_cases.py --cases official-houseindoor official-office official-restaurant official-desk --modes quick --report artifacts/experiments/phase1-quick-cases-001.json
.\.venv-moge2\Scripts\python.exe scripts/run_demo_cases.py --cases official-office official-restaurant official-desk --modes quick --report artifacts/experiments/phase1-quick-cases-002.json
.\.venv-moge2\Scripts\python.exe scripts/run_demo_cases.py --cases official-desk --modes multi --report artifacts/experiments/phase1-mapanything-desk-004.json
.\.venv-moge2\Scripts\python.exe scripts/test_multiview_e2e.py --report artifacts/experiments/phase1-multiview-upload-e2e-001.json
```

The commands above record historical report paths; use fresh names to rerun.
Doctor/35 tests/pip checks PASS; JS `node --check` PASS. GPU/API checks ran outside
the Windows sandbox because its loopback/socketpair restriction affected the
earlier TestClient execution. Repeat CLI checks need fresh output/report paths.
Actual historical commands/reports are in ignored artifacts/experiments/; reviewed
small summaries are versioned under research/experiments/phase1-multiview-001/.
Initial batch hit the still-active GPU worker guard (409) between completed jobs;
the runner now waits for `/api/health` busy=false before submitting the next job.

Verifier PASS: point/depth/gauge/intrinsics/rigid poses, PLY/GLB reload counts and
room schema. Live downloaded exports PASS CRC and every listed SHA-256. Browser
Quick Scan Office rendered 180,608/19,999 triangles and 377,887 points; Multi-View
rendered 176,850/19,999 triangles and 373,002 points. Actual orbit, zoom, keyboard
pan and reset tested, view-2 depth/RGB loaded. Browser camera_poses.json download
hash matched. Initial load-selection race and stale input name were corrected.

Three real integration failures remain recorded: scripts namespace collision,
upstream Hub code lookup and missing shared aliases under a naive state-dict load.
They were fixed; failure metrics/logs remain available rather than erased. Source
initialization errors are not labeled reconstruction-quality or accuracy results.

## Limits and next work

The Desk view adds the second wall-side appearance but the output still has
holes, fragmented furniture and incomplete floor/room enclosure. Per-view mesh
concatenation is not watertight fusion. Counts/voxel support do not measure coverage
or accuracy. Resolution differs between methods. Cold initialization/cache/load
variation means these individual pilot timings are not a statistical ranking.

Two multi-view plane candidates remain unclassified without gravity. Room width,
depth and height are null. Original/model gauge poses are retained with learned
uncalibrated meter scale; no hidden walls or missing dimensions were invented.
MULTIVIEW-002 covers more genuine scenes, owner overlapping capture plus verified
gravity/measured reference, 3–4-view VRAM evidence, and plane-support/parametric
constraint research. Owner is outside and will supply photographs later; this did
not block official-sample execution. Unity/mobile/decor/training remain deferred.

## Resume on either machine

1. Fetch origin and inspect the final branch tip/status; read AGENTS and all root
   context files, this handoff and the experiment report. Claim a new task branch.
2. Recreate only the appropriate OS environment. Never copy Windows venv/CUDA
   wheels to macOS or install MapAnything's lock over MoGe. The committed Map lock
   proves the measured Windows setup only; macOS inference is not validated.
3. For Windows demo restart use `.venv-moge2/Scripts/python.exe scripts/serve_visual_demo.py`.
   Hidden launch PID/url are in .cache/visual-demo/server.json, with server logs
   in artifacts/visual-demo. Verify Python process command/parent and project
   interpreter before stopping it; ignore unrelated child processes. No auto-start
   after reboot and no public binding/hosting were configured.
4. Large payloads (data/test-cases, models, .cache/vendor, per-job artifacts) are
   ignored and not present after clone. Fetch pinned public assets per MULTIVIEW.md
   or arrange private transfer with SHA roundtrip under ARTIFACT-001. The local
   generated ZIP includes original images, all views/maps/poses/meshes/room and
   SHA256.json; do not upload private captures without authorization.
5. MAC-001 can validate transferred GLB axes/scale/handedness in the future viewer;
   it must record its own real import/device evidence. No Mac/Unity/Xcode/iPhone,
   Android, ground-truth error, remote CI or external artifact transfer is claimed.
