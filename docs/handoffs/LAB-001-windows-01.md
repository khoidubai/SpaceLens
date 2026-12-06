# LAB-001 — Advanced reconstruction laboratory

- Date: 2026-12-07 Asia/Taipei. Experiment IDs use UTC.
- Status: in_progress, final browser/regression/publication checks pending.
- Writer: windows/codex; branch feat/windows/reconstruction-lab.
- Base: 9539cedfe42652ef29baa3e9ec451a0fa1bb13f2.
- Resume reference: fetch final published branch tip; no conversation history needed.
- Remote: origin https://github.com/khoidubai/SpaceLens.git; publication pending.
- Ownership: Windows retains this branch through final checks; macOS uses a new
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
