# PHASE1C-001 — Single-image selectable segmentation and inpainting

- Date/time and timezone:2026-12-14,Asia/Taipei.
- Status:done (functional workflow);quality limitations remain explicit.
- Writer:windows/codex.
- Branch:`codex/phase1c-object-removal`.
- Base:`644e9760ebc39dea8c1cdadd386021b5b345e207`.
- Resume reference:final commit supplied by pushed branch tip/completion message.
- Remote state:origin fetched;final push/tip verification reported after commit.
- Next writer:unassigned;owner feedback on masks and selected-removal quality.

## Goal and changes

Owner requests a separate1C single-photo interface:detect/segment interior
objects,choose individual objects and remove selected regions by actual inpainting.
No3D. Existing segmentation previously produced union masks;new worker exports
per-instance DINO/SAM2.1 masks. No new models/dependencies/downloads/training.

New object_removal.py manages validated asynchronous jobs,shared GPU exclusion,
restart recovery,explicit failures and artifact allowlist. object_worker.py runs
verified offline pretrained detection,masks and selected-mask inpainting in the
existing `.venv-defurnish`. App registers routes/lifecycle;new static/phase1c
HTML/JS/CSS provides upload,overlay pixel-hit selection,checkboxes,all/clear,
mask expansion,inpainting,result/mask downloads,EN/VI and use-result-as-input.
1A index gains only a1C navigation link;1A editor behavior and1B source unchanged.

Shared inpaint helper now accepts optional per-view text prompts,with literal
historical defaults unchanged. Final1C profile explicitly35steps/seed73/guidance9/
ControlNet0.6 and selected labels in negative prompt;25step originals retained.
Raw geometry/baseline configs/locks/results untouched. Manual1A draft preserved.

## Validation

Windows11,Python3.12.10,RTX4060 Laptop8GB. Existing `.venv-moge2` for server/checks,
`.venv-defurnish` for inference (Torch2.7.1+cu128,Transformers4.57.3,
Diffusers0.35.2;full existing environment lock applies).

- `git fetch origin`;`python scripts/doctor.py`:PASS.
- `python -m unittest discover -s tests -v`:PASS63tests,including new1C route,
  invalid selection/options,artifact rejection,missing runtime,no mock success
  and shared GPU409boundary test with no worker started.
- `node --check services/api/visual_demo/static/phase1c/app.js`:PASS.
- Actual API and browser:HTTP200page,upload genuine official Desk4032x3024,
  normalize1280x960,29instance masks,canvas TV click selectedID1,checkboxes,
  all/clear,multiple selection,actual removal,EN/VI and PNG/mask downloads:PASS.
  Console errors empty. Selection does not imply every proposal is correct.
- Eight real sequential GPU jobs:3segmentations,5removals,all completed/no OOM.
  Two live busy probes arrived after preceding jobs finished and returned202;
  their additional segmentation/removal are included,not claimed409observations.
- `python scripts/validate_phase1c.py --data-root <data-root> --jobs
  487327d61a9c45878c4d0a5a001a8b1c 5546ee60814b4a829b8aad107b6ac960
  c2531810ea0641c8956a2173099bada3 e1a45c72152041b695014c0a87bbca5f
  61c9644f04cc4b6fba73ceb1fee61c62 08983e3d3f214e629aea76587b2ed2e2
  1f85c1143d6443ce874b6cd59d595071 dc7f4f7e28d24a419ca9fe32fabb19ef
  --report research/experiments/phase1c-001/validation.json`:PASS8actual jobs.
  Checks real binary masks/pixel counts,exact selected/dilated union,dimensions
  and unchanged outside-mask pixels. Small report includes SHA256/size per payload.
- `python scripts/check_repo.py`, `git diff --check`:PASS.
- `python scripts/check_repo.py --staged`:PASS19explicit task files;
  `git diff --cached --check`:PASS.

Browser segmentation9.460s worker,0.637s DINO+1.938s SAM inference,1.4004GiB peak
allocated. Cold first segmentation60.556s. v2two-picture removal15.354s worker,
6.716s inference,3.1778GiB peak allocated. FinalPNG1,431,906bytes. Full measurement
scope and exact stage bytes/times in docs/PHASE1C.md and tracked validation.
No board-level peak sampling or ground-truth accuracy claim.

Original idle8765server was identified before restart. New verified server PID44372
serves source worktree using existing data root;route reload required restart.
A redundant launch failed with port-in-use and exited;the existing server was
kept. A restricted-shell localhost probe timed out;authorized network probes and
browser succeeded. No model inference failures occurred. Existing SAM2-video type
warning and DINOlabel deprecation warning remain visible in local worker logs;
pretrained loading diagnostics pass.

## Remaining work and artifacts

Small selected pictures disappear with soft rectangular seams. TV remains a
failure:initial profile recreates TV,second creates object-like frames. Do not
call v2 universally better or claim complete-room removal. Recall,duplicate
proposals,mislabeling,overlapping/merged masks and boundary quality need owner
feedback. Diffusion uses512long edge;exports at1280working size,not4K.

Actual jobs live under ignored `artifacts/phase1c/{id}/`:input,individual masks,
objects,request/status,metrics,removal mask,result and local worker log. Actual
full-page browser screenshot:`artifacts/phase1c/phase1c-ui.jpg`. Downloaded result
and mask also saved through the real browser. No payload upload/private artifact
store configured;Git contains only text/metrics/hash evidence.
UI state is tab-local;reload returns an empty UI,while job files persist.
Use-result-as-new-input is implemented;an additional GPU cycle on its generated
output was not run. No macOS/phone test or complete3D room validation.

## Resume steps

1. Fetch branch/read AGENTS,memory,this handoff and docs/PHASE1C.md.
2. Open `http://127.0.0.1:8765/phase1c`.1A `/`,1B `/phase1b` remain available.
3. If restarting,run existing demo Python with `scripts/serve_visual_demo.py
   --data-root <existing-data-checkout> --port 8765`;one server per data root.
4. Upload JPEG/PNG,run detection,review colored masks,select by image/checkbox,
   remove and compare/download. Use English category prompts and threshold to
   inspect recall changes;always retain original/masks/results and named settings.
5. Claim a new task before edits. Improve masks/targeted removal on owner captures;
   no automatic training/new architecture or promotion into complete1B.
