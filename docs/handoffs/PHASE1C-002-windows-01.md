# PHASE1C-002 — Better inpainting survey

- Date/time and timezone:2026-12-14,Asia/Taipei.
- Status:done (survey);execution not started.
- Writer:windows/codex.
- Branch:`codex/phase1c-inpainting-survey`.
- Base:`3e266a786d11ad1062707f6d35be53cecf62bb9e`.
- Resume reference:final commit supplied by pushed branch tip/completion message.
- Remote:origin fetched;final push/tip verified after commit and reported separately.
- Next writer:unassigned;owner acceptance of a named execution pilot first.

## Goal and changes

Owner reports mask expansion20 improves1C and asks to survey better inpainting.
Created research/survey/PHASE1C_INPAINTING.md and
research/survey/phase1c-002/source-audit.json;updated root memory and ADR-0018.
No implementation,environment modification,weight payload,GPU run or server
restart. Existing1A/1B/1C and owner presentation remain untouched.

Proposal:LaMa lightweight comparison,PowerPaint v2-1 primary practical generative
candidate,ObjectClear higher-memory task-aligned alternative. BrushNet is reserve;
FLUX Fill deferred for12B/gating/offload cost. Official sources contain runnable
inference and pretrained references,but no inspected proof of this laptop's8GB
compatibility. Source/weight licenses and underlying base-model terms differ.

Mask observation:radius20 at1280working long edge becomes about8pixels at512
diffusion. This is a code-derived scale calculation,not a quality measurement.
Propose brush/relative expansion,context crop,controlled feathering and a
noControlNet ablation. Keep exact mask and coordinates fixed for model comparison.

## Validation

Windows11/Python3.12.10. Session `git fetch origin` and explicit demo environment
`python scripts/doctor.py`:PASS.
Read official READMEs,inference/config/dependency/license files and model cards
through web tools. Public API audit obtained4source revisions and3model revisions
with weight paths,declared LFS SHA/size,gating and license metadata.
Unauthenticated HEAD requests at pinned revisions returned200 for:

- ObjectClear `unet/diffusion_pytorch_model.fp16.safetensors`.
- ObjectClear `postfuse_module/model.fp16.safetensors`.
- PowerPaint v2-1 `PowerPaint_Brushnet/diffusion_pytorch_model.safetensors`.
- PowerPaint v2-1 `PowerPaint_Brushnet/pytorch_model.bin`.

No signed redirect URLs,secrets or private captures saved. Publisher hashes are
not computed payload verification;no files downloaded. LaMa's official Drive
weight binary/access/hash remains unverified. FLUX access agreement not accepted.
Final required checks use existing `.venv-moge2/Scripts/python.exe`:
`python scripts/check_repo.py`, `python -m unittest discover -s tests -v`,
`git diff --check`:PASS;63Python tests. `python scripts/check_repo.py --staged`:
PASS7task files;`git diff --cached --check`:PASS. Application/model/config/env
diff versus base:empty. New candidate GPU/quality/macOS checks:NOT RUN (survey scope).

## Remaining work and blockers

No blocker to the survey. Native Windows adapters/dependency ports,actual
checkpoint verification,offload compatibility/peak VRAM and matched visual
quality remain untested. PowerPaint pins legacy Diffusers/Transformers;ObjectClear
has SDXL+image encoder/fusion and approximately7.82GB of FP16 component files,
before activations. Storage size is not VRAM. No global quality winner claimed.

## Resume steps

1. Fetch branch/read shared memory,this handoff and survey before edits.
2. Obtain owner acceptance for named pilot scope;do not execute every reviewed
   architecture solely because it appears in the report.
3. Create a new task/branch and isolated environments;keep existing demo reference.
   Resolve licenses/access,pin/verify bytes and model state before actual inference.
4. Reuse saved real Desk inputs and identical radius20mask for first model
   comparison;separately name ROI/mask changes. Record real OOM/failures without
   silently changing settings. No ground-truth accuracy is available.
5. Only add selectable1C options after actual quality and8GB measurements.
