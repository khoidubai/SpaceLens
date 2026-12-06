# LAB-001 — Advanced reconstruction laboratory

- Date: 2026-12-07 Asia/Taipei. Experiment IDs use UTC.
- Status: done within acceptance permitting documented unavailable models.
- Writer: windows/codex; branch feat/windows/reconstruction-lab.
- Base: 9539cedfe42652ef29baa3e9ec451a0fa1bb13f2.
- Resume reference: fetch final published branch tip; no conversation history needed.
- Remote: origin https://github.com/khoidubai/SpaceLens.git; source checkpoint 2be8323 pushed and remote SHA verified; final evidence/UI commits follow on the same branch.
- Ownership: Windows task writer finished; macOS uses a new
  branch for CPU/viewer import after fetching, never installs Windows CUDA locks.

## Goal and changes

Owner's Advanced Reconstruction and Automated Benchmark Laboratory request.
New configs/models.json; services/api/lab; model-native lab_adapter, lab_geometry,
lab_accuracy; lab HTML/CSS/Three.js; Windows DA3/Pi3X locks; setup/download and real
E2E scripts/tests. Existing Quick/Multi source/environments remain preserved;
a shared thread/process GPU lease connects old/new workers. Root memory, README,
model survey, user/capture guide and measured report accompany source.

See docs/LABORATORY.md for exact setup/measurement/export semantics, and
research/survey/LAB_MODELS.md for source pins/licenses/verified failure messages.
Six working models ran strict real weights; Omega access and Loop compatibility
remain blocked, never reported as integrated.

## Validation so far

Windows 11 / Python 3.12.10 / torch 2.7.1+cu128 / RTX4060 Laptop 8188MiB.
`python scripts/doctor.py` PASS. `.venv-moge2/Scripts/python.exe -m unittest discover
-s tests -v`: 42 PASS. Setup source/lock checks and pip check DA3/Pi3X PASS.
Six-model E2E EXP-20261206-163717-d81bd0dd: 52 GPU runs, 39 measured raw/refined/
TSDF output sets verified, CSV/XLSX/JSON/Markdown/charts/ZIP valid. The first export
read raced a still-writing ZIP (IncompleteRead); fixed by atomic ZIP publication;
existing export re-verification PASS. controls-001 first failed its test assertion
using incorrect cleanup field names; actual cleanup was zero. Corrected test
controls-002 PASS: actual OOM and continuation, retry-only-failed, cancelled worker,
resident load/unload zero allocated/reserved, post-cancel inference, immediate ZIP
CRC and metrics-only retention. Failed logs remain local. No fake reconstruction.

## Blockers and remaining evidence

Omega: actual HTTP401 GatedRepo. Loop: official expected16-block fusion/taps[7,11]
guard rejects available MapApacheV1; other released wrappers do not support these
DA3 S/B/L or Pi3X checkpoints. Pi3X BF16 no kernel; explicit FP16 works. Only
1/2-view 280 profiles measured across all six; 4–32 views/higher resolutions are
unproven. Reference accuracy/layout/dimensions are N/A. No Mac/iPhone/Unity GPU
result, external artifact upload or observed GitHub CI is claimed.

## Resume steps

1. Read AGENTS and root memory. Fetch origin and inspect branch/worktree. Use
   docs/LABORATORY.md for isolated Windows source/weights setup, not global pip.
2. Launch `.venv-moge2/Scripts/python.exe scripts/serve_visual_demo.py --port 8765`;
   visit http://127.0.0.1:8765/lab and baseline `/`. Avoid starting a second server.
3. Read research/experiments/LAB_001.md and its lightweight evidence. Local binary
   experiment trees live under artifacts/benchmarks; Git does not contain them.
4. To reproduce: scripts/test_lab_e2e.py --report artifacts/lab/e2e-fresh.json,
   scripts/test_lab_controls.py --report artifacts/lab/controls-fresh.json, both
   with `.venv-moge2/Scripts/python.exe`. These execute actual GPU work sequentially.
5. Mac: fetch source, inspect sanitized reports/coordinate contract; transfer a
   chosen GLB/ZIP + manifests privately and verify SHA before Unity/import work.
   Record CPU/import tests in a new MAC-001 handoff. Owner captures can be added
   later using docs/DATASET_CAPTURE.md. No hidden structure should be fabricated.

## Final validation and exact evidence

- Clean-source repeat: `.venv-moge2/Scripts/python.exe scripts/test_lab_e2e.py
  --report artifacts/lab/e2e-laboratory-002.json`: PASS, experiment
  EXP-20261206-165719-2f1ffc46, source2be8323 dirtyfalse,52runs/39measured,
  39raw/refined/TSDF sets, real CSV/XLSX/JSON/Markdown/12SVG charts/ZIP.
- `.venv-moge2/Scripts/python.exe scripts/test_lab_controls.py --report
  artifacts/lab/controls-002.json`: PASS. See controls.json for exact IDs/errors.
- `.venv-moge2/Scripts/python.exe scripts/test_visual_demo_e2e.py`: PASS;
  `.venv-moge2/Scripts/python.exe scripts/test_multiview_e2e.py --report
  artifacts/lab/baseline-multiview-regression.json`: PASS, Quick+Multi real CUDA.
- `.venv-moge2/Scripts/python.exe scripts/setup_lab_runtime.py --models
  da3-base pi3x`: PASS, exact upstream source pins, both pip checks.
  Both original baseline interpreter `-m pip check` commands PASS.
- `.venv-moge2/Scripts/python.exe -m unittest discover -s tests -v`:43 PASS.
  `node --check services/api/visual_demo/static/lab.js` and lab-viewer.js PASS;
  scripts/check_repo.py (working/staged) and git diff --check PASS.
- Actual Windows browser QA: DA3Base2v Generate/TSDF,117600rawpoints,
  depth/confidence280x210, camera frusta, raw/refined/TSDF, pan/reset/fullscreen
  exit/actual PNG, history after restart, table filter/sort,12loadedcharts,
  DA3/Pi dual viewer with cross-model sync disabled,8model cards6passed2gated,
  VerifyCheckpoint action, dataset folder import/reorder/revision, configuration
  reload and one-checkbox DA3Small benchmark EXP-20261206-170405-0c955acf.
  Its chosen output directory/models retention/selected ZIP passed CRC/content.
- Fixed hidden-page aspect0 -> invalid camera positions on reopen; fullscreen
  exit is inside the viewer. Same-origin screenshot route stores actual canvas
  PNG under ignored lab-exports/screenshots; Pillow and HTTP SHA checks passed.
- Source-level adapter/geometry clean pilot remains2be8323. Final UI fixes do
  not change its measured prediction/export semantics. Newer model smoke markers
  select the exact successful unit and exclude warmups.
- Sanitized evidence: research/experiments/lab-001/{initial-pilot,
  clean-source-pilot,controls,browser-qa,baseline-regression}.json, plus LAB_001.md.
  Local 210804653-byte clean pilot ZIP has SHA in clean-source-pilot.json;
  no binary artifacts, scans, images, credentials or weights were committed.

The server is intentionally retained at http://127.0.0.1:8765/lab (baseline `/`).
No GPU job is intentionally left active. Server process identity is local-only in
.cache/visual-demo/server.json. Use health/model runtime endpoints before restart.
Remaining external work is LAB-002/ROOM-EVIDENCE-001/ARTIFACT-001/MAC-001, not
unimplemented baseline inference. No remote artifact upload/CI/Mac claim.

Final viewer race regression: selecting an output while the previous GLB was
still downloading could render both objects. Latest-load generation checks now
dispose stale arrivals; actual rapid raw/TSDF/refined switching stays at exactly
19,999 refined triangles instead of 51,576 + 19,999. Browser recheck PASS. This
UI correction does not alter raw predictions or clean-source benchmark values.
Final restart retained all52 historical rows, six verified runtimes and idle GPU.
Download Model HTTP action also passed using existing pinned source/runtime/weights.
