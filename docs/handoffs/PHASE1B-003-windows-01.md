# PHASE1B-003 — Real isolated defurnishing pilot, integration held

- Date/time and timezone: 2026-12-14, Asia/Taipei.
- Status: ready_for_handoff. Memory feasibility complete; room-quality gate
  failed,conditional1B integration remains unimplemented.
- Writer: windows/codex.
- Branch: codex/phase1b-defurnishing-pilot.
- Base commit: 77dda1c82f41c69439fb0944918fd7cac300a114.
- Resume reference: final commit supplied by pushed branch tip/completion message.
- Remote state: origin fetched and published base verified. Final branch push
  is verified after commit; its exact resulting hash is reported outside this file.
- Next writer: unassigned; claim PHASE1B-004 on a new branch for quality-method
  review. No additional training/architecture installed by this task.

## Goal and changes

Owner accepted core pretrained stack and requested actual RTX4060 tests in a
separate environment,measured VRAM/time and1B integration if viable,keeping1A.
The technical runtime worked; actual image/3D quality failed,so1B is not enabled.

New `ml/defurnishing/{models,geometry}.py` and package init; scripts
prepare_defurnishing.py,run_defurnishing.py,verify_defurnishing.py; pinned
configs/defurnishing.json and separately named defurnishing-pilot-v2.json;
environments/windows/defurnishing/{requirements.in,requirements.lock,README.md};
tests/test_defurnishing.py; measured PHASE1B_003.md and phase1b-003/validation.json.
Updated root memory,README,docs/PHASE1B.md and survey status note. ADR-0014
records execution authorization and quality-based integration hold.

Original checkout's modified PPTX remains untouched. Source worktree reused the
original checkout as explicit data root. New `.venv-defurnish` and ignored
models/defurnishing payloads live there,not inside baseline environments.
Actual weights total4,421,133,081 bytes including downloaded configs/cards;
per-file SHA256 and publisher checkpoint hashes are in tracked evidence.

## Validation

Windows11/AMD64,Python3.12.10,RTX4060 Laptop8188MiB,driver621.14.
Torch2.7.1+cu128,Transformers4.57.3,Diffusers0.35.2,Accelerate1.12.0.
Use `<data-root>/.venv-defurnish/Scripts/python.exe` for new inference; existing
`<data-root>/.venv-moge2/Scripts/python.exe` for API/repository/overview checks.
Exact commands below were run from the source worktree with those interpreters
and the actual original data checkout substituted for `<data-root>`:

- `python -m venv <data-root>/.venv-defurnish`; new environment pip
  `install -r environments/windows/defurnishing/requirements.in`: PASS.
- `python -m pip check` in new environment: PASS,no broken requirements.
  `pip freeze` recorded matching requirements.lock; no baseline pip install.
- `python scripts/prepare_defurnishing.py --data-root <data-root>`: PASS,
  pinned download bytes and SHA256 verified; no credential or external inference.
- `python scripts/run_defurnishing.py --data-root <data-root> --source <source>
  --source-run-id <id> --output <fresh-directory>`:
  mask-only House/Desk via `--masks-only`,full House v1/v2,Desk andOffice: six
  real sequential executions,no OOM. v2 explicitly adds
  `--config configs/defurnishing-pilot-v2.json`; all artifacts preserved.
- Source mappings: House `artifacts/moge2-houseindoor-001`,run baseline-houseindoor;
  Desk `artifacts/visual-demo/jobs/0488216acbed442b972f5f125e220d37/full`;
  Office `artifacts/visual-demo/jobs/4e0093fd5b824efbaf11b4bff18d794c/full`.
  Outputs `artifacts/phase1b/defurnish-pilots/{house-masks-001,desk-masks-001,
  house-full-001,house-full-002,desk-full-001,office-full-001}`.
- Full worker times18.875475/19.847204/23.847807/17.936025s,respectively;
  highest stage allocated3,482,817,024 bytes (3.2436GiB),reserved peaks in evidence.
  Maximum sampled board use4,643,094,528 bytes includes desktop/background.
  Max full-worker sampled RAM6,091,911,168 bytes. Times exclude source reconstruction
  and finalZIP. These are functional runs,not controlled model-quality rankings.
- `python scripts/verify_defurnishing.py --source <source> --output <result>`
  for four full outputs: PASS,actual GLB/PLY counts/textures/finite geometry,
  ZIP CRC,raw artifact hashes,unchanged pixels outside mask,null dimensions and
  inferred/unsupported-mask consistency. House v1 `--overview` rendered three
  exported-point-cloud angles and actual input/mask/generated image; inspected.
- Direct visual review: FAIL for all four full outputs. New/residual furniture,
  warped textures,view inconsistencies and unsupported hidden regions. No GT
  accuracy or successful empty whole-room reconstruction claimed.
- `python -m unittest discover -s tests -p test_defurnishing.py -v`:
  initial fixture failure because synthetic depth and pointZ disagreed; corrected
  fixture and added actual-source depthZ validation. Final5 geometry checks PASS.
- `python scripts/doctor.py`: PASS,infrastructure only.
- `python scripts/check_repo.py`: PASS,247 tracked/unignored files including
  this final handoff.
- `python -m unittest discover -s tests -v`: PASS,57 tests. Existing nonfatal
  Starlette/httpx warning. Model processor/model-type/deprecation warnings remain;
  SAM missing/unexpected/mismatched/error loading diagnostics were explicitly empty.
- `git diff --check`: PASS.
- `python scripts/check_repo.py --staged`: PASS,23 explicit task files.
- `git diff --cached --check`: PASS.
- `git diff --quiet 77dda1c -- services/api/visual_demo/static/room-editor
  services/api/visual_demo/static/phase1b services/api/visual_demo/app.py
  configs/moge2.json configs/mapanything.json environments/windows/moge2
  environments/windows/mapanything`: PASS,no app/baseline-source diff.
- Loopback GET `/`,`/phase1b`,`/api/health`: all200; main HTML byte-identical to
  unchanged1A source. No browser/localStorage interaction and no server restart.

NOT RUN: new browser generation/export E2E,because the conditional integration
gate failed; no new UI exists. No4-view,owner reference capture,calibrated accuracy,
macOS/mobile or training result. Baseline functional tests above still pass.

## Remaining work and blockers

The blocker is quality,not VRAM. Generic image inpainting plus this prototype's
bounded semantic-plane completion does not solve room defurnishing. Do not turn
export validity or memory fit into a successful1B claim. Missing dimensions stay
null; raw geometry is unchanged. New runtime/images/results remain local; binary
artifact sharing still requires a private verified transfer under ARTIFACT-001.
GitHub CLI unavailable in previous survey; no PR created. Publish branch for review.

## Resume steps

1. Fetch this branch; read root memory,ADR-0014,PHASE1B_003.md and evidence JSON.
   Preserve unrelated PPTX edits. Claim PHASE1B-004 before changing shared files.
2. Inspect local actual input/mask/generatedRGB/GLB/point-cloud overview and
   quality failures. Retrieve/verify payload hashes on another machine before
   claiming reproduced results; public pinned weights can be downloaded afresh.
3. Reassess learned room-specific removal/multi-view completion and structural
   support; survey before installing another architecture/training. Neither
   MVInpainter nor additional models were executed by this core-stack pilot.
4. If changing profiles,use a new config ID and fresh directory; retain failed
   runs and timing scope. New inference must hold existing cross-process GPU lease.
5. Only after coherent empty3D passes,wire a separate1B job/view/export flow,
   preserve1A source/draft,then perform actual upload-to-export browser E2E.
   Existing service remains http://127.0.0.1:8765/ with original proposal helper.
