# PHASE1B-004 — Actual MVInpainter pilot and matched comparisons

- Date/time and timezone:2026-12-14,Asia/Taipei.
- Status:done (requested isolated experiment);corrected complete-room1B unfinished.
- Writer:windows/codex.
- Branch: `codex/phase1b-mvinpainter-pilot`.
- Base commit: `54f480c99a1a5a253426abe3347bd2614034d5db`.
- Resume reference:final commit supplied by pushed branch tip/completion message.
- Remote state:origin fetched and base verified;final branch push and exact tip
  verification are performed after commit and reported outside this file.
- Next writer:unassigned;claim PHASE1B-005 on a new branch before editing.

## Goal and changes

Owner explicitly requested MVInpainter in its own environment,actual RTX4060
VRAM/time and comparison of removal/multi-view consistency,keeping1A unchanged.
Owner values partial prototype progress; report selective gains separately from
the whole-room gate rather than describing all imperfect results as worthless.

New pinned configs `mvinpainter.json`,`mvinpainter-room4.json`,`mvinpainter-room8.json`;
isolated `environments/windows/mvinpainter/`; adapters
`ml/defurnishing/{mvinpainter,mmflow_compat}.py`; scripts
`prepare_mvinpainter.py`,`run_mvinpainter.py`,`mvinpainter_matched_baseline.py`,
`compare_mvinpainter.py`,`validate_mvinpainter_pilot.py`;3coordinate tests.
Updated root memory,README,docs/PHASE1B.md,ADR-0015,experiment report and manifest.

Full released MV-F256 state and real RAFT strictly restored. Native compatibility
uses hashed isolated code copies (RAFT-only eager registry,2token-shift clones),
not a fake optical-flow implementation. Pristine pinned vendor remains intact.
Read-only verified SD auxiliary files reused;baseline environments are unchanged.
No app/static/1A/1B code,manual draft,raw reconstruction or service restart.
Original data checkout's user-modified presentation remains untouched.

## Results and limits

4actual MV runs:Desk pair forward/reverse,official room4/8 genuine views.
Peak allocated3.9259/4.3716/5.2610GiB;8view sampled whole-board7.0781GiB.
No OOM. MV inference12.541–16.785s,worker31.715–59.607s,excluding prior geometry,
segmentation/reference creation and later comparisons/3D exports. Single runs,
not a controlled speed ranking. No claims for higher resolution/more views.

Official shoes disappear with generally coherent rug across selected views.
Only shoes were masked;remaining furniture is not a failed all-room removal test.
Desk still has generated/residual furniture-like shapes. Same-reference256
consistency proxy worsens forward55.390->62.013,improves reverse62.360->44.857;
not accuracy. Fixed Desk anchor itself is flawed.2/4views are outside documented
8–24frame fine-tuning range. No ground truth/calibrated dimensions.

Desk GLB/PLY changes appearance on prior partial geometry,with observed/inferred
node provenance retained;it does not demonstrate newly inferred empty3D geometry.
Official sample lacks calibrated camera/depth in this pilot;no fake3D export.
Two failed attempts preserved (missing scheduler key,overlapping PyTorch writes),
plus installation/import failures documented in PHASE1B_004.md.

## Validation

Windows11 AMD64,Python3.12.10,RTX4060 Laptop8GB. New env
Torch2.7.1+cu128,Diffusers0.29.2,Transformers4.37.0,PEFT0.8.2,
Accelerate0.30.1,MMFlow0.5.2,MMCV1.7.2. Actual freeze is committed.

Commands below ran from source worktree with `<data-root>` set to the existing
ignored data checkout. `<mv-python>` means its `.venv-mvinpainter/Scripts/python.exe`,
`<old-python>` its `.venv-defurnish/Scripts/python.exe`,and `<test-python>` its
existing `.venv-moge2/Scripts/python.exe`.

- `<mv-python> -m pip check`:PASS,no broken requirements.
- `<test-python> scripts/doctor.py`:PASS at session start;remote fetched.
- `<mv-python> scripts/prepare_mvinpainter.py --data-root <data-root>`:
  PASS,official archive/RAFT SHA and extracted-file/CRC verification.
- `<mv-python> scripts/run_mvinpainter.py --data-root <data-root> --case desk
  --output <data-root>/artifacts/phase1b/mvinpainter-pilots/desk-forward-003`:PASS.
  Earlier `desk-forward-001`/`002` failed;never overwrite their results.
- Same command with `--reverse` and output `desk-reverse-001`:PASS.
- Same command with `--case official-room --config configs/mvinpainter-room4.json`
  and output `official-room4-001`:PASS.
- Same with `configs/mvinpainter-room8.json`/`official-room8-001`:PASS.
- `<old-python> scripts/mvinpainter_matched_baseline.py --data-root <data-root>
  --mv-run <...>/desk-forward-003 --output <...>/desk-sd256-forward-001`:PASS;
  repeated with reverse run and `desk-sd256-reverse-001`:PASS.
- `<old-python> scripts/compare_mvinpainter.py --data-root <data-root>
  --mv-run <...>/desk-forward-003 --baseline <...>/desk-sd256-forward-001`:PASS;
  reverse equivalents:PASS. Real comparison sheets and GLB/PLY exports.
- `<old-python> scripts/validate_mvinpainter_pilot.py --data-root <data-root>`:
  PASS,4real runs/2matched comparisons/2preserved failures;GLB reload/count,
  real finite flow,input/reference hashes and unchanged unmasked target pixels.
- `<test-python> scripts/check_repo.py`:PASS.
- `<test-python> -m unittest discover -s tests -v`:PASS,60tests.
- `git diff --check` and `git diff --cached --check`:PASS.
- `<test-python> scripts/check_repo.py --staged`:PASS,24explicit task files.
- `git diff --exit-code 54f480c99a1a5a253426abe3347bd2614034d5db -- services apps
  packages ml/reconstruction ml/defurnishing/models.py ml/defurnishing/geometry.py
  configs/moge2.json configs/mapanything.json configs/defurnishing.json
  environments/windows/defurnishing environments/windows/moge2
  environments/windows/mapanything`:PASS,unchanged.
- Actual HTTP GET `/` and `/phase1b`:200;bytes equal current unchanged
  `static/room-editor/index.html` and `static/phase1b/index.html` respectively.
  Service remains at `http://127.0.0.1:8765/`. No browser interaction was needed.
- Reviewed actual forward/reverse comparison sheets and official4/8view contact
  sheets. macOS/GPU portability,phone captures and end-to-end cleared3D:NOT RUN.

## Artifacts and remaining work

Portable `research/experiments/phase1b-004/validation.json` contains hashes/metrics,
compatibility changes and source/lock identity. Source hashes are captured at
validation;guard-only changes can follow measured runs. Actual payloads remain
ignored under `artifacts/phase1b/mvinpainter-pilots/`:input/masks/reference,raw
predictions/composites,real flow,metrics,contact sheets,Desk comparisons/GLB/PLY.
Weights remain in `models/mvinpainter/`;runtime/source copies in ignored cache.
No private storage upload has occurred;Git alone does not transfer these files.
Check component licenses before redistribution;source license is not a blanket
license for MV/SD/RAFT weights.

No blocker to reproducing the tested Windows profiles. Quality remains limited
by large masks,flawed first reference,partial observed geometry and unknown hidden
surfaces.1B remains the old proposal helper;no promise of an empty-room generator.

## Resume steps

1. Fetch `origin/codex/phase1b-mvinpainter-pilot`;read AGENTS/root memory,this
   handoff and research/experiments/PHASE1B_004.md before changes. Preserve dirty
   owner files. Claim PHASE1B-005 on a new branch with explicit write ownership.
2. Restore payloads through an agreed private transfer,verify manifest hashes;
   do not claim macOS reproduction from a Git fetch. Follow isolated-env README.
3. Inspect official8view contact sheet and both Desk comparison sheets. Preserve
   useful selective-removal evidence alongside the visible failure cases.
4. Use new output IDs. Evaluate clean reference/reviewed masks on overlapping
   same-room views before expanding furniture area. Owner photos may arrive later.
5. Only claim improved3D after actual geometry/architecture completion and orbit
   validation;preserve observed/inferred/user provenance and manual1A independently.
