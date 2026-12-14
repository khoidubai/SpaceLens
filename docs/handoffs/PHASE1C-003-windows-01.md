# PHASE1C-003 — Real removal-model pilots and1C LaMa selector

- Date/time and timezone:2026-12-14,Asia/Taipei.
- Status:done (pilots and conditional integration);PowerPaint quality held.
- Writer:windows/codex.
- Branch:`codex/phase1c-removal-model-pilots`.
- Base commit:`7410f6cead25a463e39014e1fdb1ecf4c7001c44`.
- Resume reference:final commit supplied in completion message/pushed branch tip.
- Remote:origin fetched;final commit push and exact remote tip checked separately.
- Next writer:unassigned;owner review is next. macOS must fetch branch and cannot
  assume Windows CUDA measurements imply Mac runtime support.

## Goal and changes

Owner explicitly requested LaMa/PowerPaint v2.1 on the same real photo and20px
mask,in separate environments,measured VRAM/time and conditional1C selector,
preserving1A/1B. Also ran the identical official Desk TV case with matched SD
reference. Six successful real runs;one failed initial LaMa load preserved.

Changed `ml/defurnishing/removal_adapters.py`,new registry,new Windows env
declarations/freezes/READMEs,preparation/case/pilot/verifier scripts,1C router/
worker/static UI,tests and shared memory/report. `validate_phase1c.py` adds an
optional task label without changing old behavior. Existing1A/1B/configs/locks
and original SD branch remain unchanged. GPU lease retained;no parallel inference.

LaMa experimentally selectable;SD default. PowerPaint disabled after Desk output
invented contents. LaMa also extends poster texture incorrectly. No accuracy or
whole-room restoration claim. See ADR-0019 and
`research/experiments/PHASE1C_003.md` for exact methods/limitations/licensing.

## Validation

Windows11,Python3.12.10,RTX4060 Laptop8GB. Separate `.venv-lama` and
`.venv-powerpaint` use Torch2.7.1+cu128. Original `.venv-moge2` serves demo/tests;
original `.venv-defurnish` runs reference/segmentation. No baseline env upgraded.

Commands below run in source checkout;`$dataRoot` names existing data checkout.

```powershell
& "$dataRoot/.venv-moge2/Scripts/python.exe" scripts/doctor.py
& "$dataRoot/.venv-lama/Scripts/python.exe" -m pip check
& "$dataRoot/.venv-powerpaint/Scripts/python.exe" -m pip check
& "$dataRoot/.venv-moge2/Scripts/python.exe" scripts/verify_removal_pilots.py --data-root $dataRoot --report research/experiments/phase1c-003/validation.json
& "$dataRoot/.venv-moge2/Scripts/python.exe" scripts/validate_phase1c.py --data-root $dataRoot --jobs e1ebd19420c94d69858cb5b76cc481a6 668fe279b0cf44c8959736d7da38a343 --report research/experiments/phase1c-003/browser-validation.json --task PHASE1C-003
& "$dataRoot/.venv-moge2/Scripts/python.exe" -m unittest discover -s tests -v
node --test tests/phase1a-model.test.mjs tests/phase1a-furniture.test.mjs
& "$dataRoot/.venv-moge2/Scripts/python.exe" scripts/check_repo.py
git diff --check
& "$dataRoot/.venv-moge2/Scripts/python.exe" scripts/check_repo.py --staged
```

Doctor and both pip checks PASS. Six pilot validations plus retained failure
PASS;2actual browser mask/export validations PASS.64Python tests and13Node tests
PASS. Repo/staged/whitespace guards PASS before final commit.
Owner case LaMa0.3397s inference/6.0570s worker/0.3203GiB peak allocated;
PowerPaint19.8689s/39.3958s/4.4038GiB. No OOM. See full JSON for original bytes,
reserved/board samples and output sizes;no repeated speed/accuracy claim.

Browser public Desk upload,29masks,TV selection,LaMa20px actual removal,result/
mask downloads SHA256match,EN/VI preserving model and zero console errors PASS.
UI removal0.6806s inference,23.3360s worker,0.3628GiB. Both1A/1B HTTP200 content
equals unchanged source. Explicit `git diff --exit-code 7410f6c --` over original
room-editor/phase1b/proposals/configs/baseline env directories returned0.

Independent runs used `run_removal_pilot.py --case {owner-current20,desk-tv20}
--model {reference,lama,powerpaint} --output <fresh-folder>` with corresponding
environment. Original names and exact hashes in `phase1c-003/validation.json`.
Preparation verified full official PowerPaint LFS hashes and LaMa author ZIP CRC
plus computed hashes. Strict model restoration and enabled safety checker proven
by actual executions,not merely import tests.

## Remaining work and blockers

No infrastructure blocker. Quality limitations remain:LaMa texture continuation,
PowerPaint regenerated contents;owner private result visual review pending.
No clean-room ground truth,unseen dimensions or broad-scene quality conclusion.
PowerPaint disabled intentionally,not failed VRAM. No new mask/ROI experiments.

Initial LaMa restricted-checkpoint load rejected real metadata;retained failed run
and initial source-copy hash. Final uses pristine source+real known-type allowlist,
strict all-generator keys. PowerPaint Python3.12 tokenizer compatibility and legacy
position buffer handled explicitly;initial new-env NumPy dependency conflict
resolved. Both final pip checks PASS. No unrestricted pickle or safety bypass.

Mac environment/inference NOT RUN. Binary transfer NOT configured/verified;
only code/metrics/hashes in remote. Private owner captures/results stay on this
machine. Original checkout's user-modified presentation is untouched.

## Resume steps

1. Fetch origin and check out task branch in a clean owning checkout. Read root
   memory,ADR-0019,experiment report and env READMEs before changes.
2. Locate the separate data checkout. Local payloads:
   `artifacts/phase1c-removal-pilots/`,including both contact sheets and raw outputs;
   private owner sheet must not be copied into prompts/Git. Official UI screenshot
   `phase1c-lama-ui.jpg`;browser jobs under `artifacts/phase1c/`.
3. Windows demo remains loopback8765,started hidden,server PID44952. Verify current
   PID/command before any restart;do not kill an unrelated process or active GPU
   job. Logs `artifacts/phase1c-server/models-{stdout,stderr}.log`. Existing
   `scripts/serve_visual_demo.py --data-root <data-root> --port 8765` from source
   uses original `.venv-moge2` server interpreter. Only one server per data root.
4. Refresh/open `/phase1c`;select experimental LaMa after segmentation and compare
   to SD. PowerPaint entry remains disabled.1A `/` and1B `/phase1b` are independent.
5. Next PHASE1C-004:owner review first,then an explicit broader mask/context quality
   protocol. Do not enable PowerPaint or promote to1B solely because8GB fits.
