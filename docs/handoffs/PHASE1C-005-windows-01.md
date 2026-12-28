# PHASE1C-005 — Small local background VLM

- Status:done,experimental optional integration;quality improvement unmeasured.
- Writer:windows/codex. Branch:codex/phase1c-small-vlm.
- Base:4359dad (background prompt);final commit supplied separately.
- Owner explicitly authorized small pretrained local VLM integration.
- Remote:origin fetched;final push/tip checked on completion.

## Changes

SmolVLM-256M-Instruct official Apache2 checkpoint,revision
`d039ab0d4b9311b617e8ffec1d06c8464364aeb3`. No training,new dependencies,remote
code or external inference. Reuses unchanged isolated .venv-defurnish with
Torch2.7.1+cu128,Transformers4.57.3. Native safetensors verified against publisher
LFS hash;local pinned config/tokenizer hashes retained in verified-files.json.
Model weights and all private captures remain outside Git.

New background_vlm adapter,safe preparation script,suggest API/worker dispatch,
EN/VI Suggest/Use buttons and contract test. Selection-sensitive adoption key
prevents using old suggestion for a different selected set. Display via textContent,
explicit user adoption/edit before SD. No automatic removal. LaMa cannot consume
text;PowerPaint remains disabled. Original1A/1B untouched.

Model receives a context crop around selected boxes;single512px image,BF16,
eager,no splitting,three greedy32token questions. Raw response/review text,instruction,revision,
strict loading and actual stage GPU/time stored in local metrics. Shared GPU
lease and in-process lock serialize all workers;process exits before SD starts.
Hypothesis only;no recovered hidden surfaces or measured accuracy claim.

## Validation and limitations

Doctor PASS.66Python tests PASS,JS syntax PASS. Preparation had HTTP stalls and
partial transfer timeouts;bounded native download chunks retain completed parts,
unique cache keys and full SHA check. No fake weights or mock output fallback.
Actual pilot/UI results are recorded in the final evidence section below.

## Resume

Fetch branch,read root memory,docs/PHASE1C.md and PHASE1C_SMALL_VLM.md. Existing
data checkout supplies models/ and .venv-defurnish. Prepare with
`.venv-defurnish/Scripts/python.exe scripts/prepare_small_vlm.py --data-root <data>`.
Restart existing8765 demo only after verifying no active GPU jobs. Refresh1C,
select SD-ControlNet and objects,click Suggest background with AI,review,Use,
edit and Remove. Never present suggestions as known hidden structure. Broader
same-mask/seed quality comparisons remain a separate next task.

Final conditioning uses three simple VQA questions (wall color,floor,lighting). Answers without the requested surface keyword or mentioning furniture are excluded from the adoption draft;all raw answers remain local. This conservative filter is not a semantic accuracy guarantee. The public Desk draft retains wall color;floor/lighting answers are unsuitable. Initial red-box/free-caption trials are retained and not represented as final quality successes.

## Executed evidence

4successful actual VLM trials on official public Desk,all retained with raw text
in research/experiments/phase1c-005/validation.json. First misunderstood red-box
instruction;processor call ignored splitting keyword. Distinct next run sets
image_processor attributes explicitly and records [1,1,3,512,512],splitting false.
Free caption and unfiltered3question drafts include unwanted object descriptions;
final conservative draft keeps only The wall is orange. These are quality
limitations,not repaired/fabricated successful descriptions. No OOM or fallback.

Final browser VLM35af98fb438d4f55a93b930999deff8f:4.9774917s inference,
15.8809231s worker,700236288bytes peak allocated (0.6521459GiB).
Actual browser segmentation d27c2a7a7ad14b75b01536d32c66515b,removal
cecf321077624d3e81912cdab74d99e7 using exact adopted prompt,mask20px.
SD11.0248366s inference/26.0977047s worker/3412152832bytes allocated.
2artifact validations PASS:binary masks,selected dilation union,all outside
pixels identical. Effective prompt confirmed in local request/metrics.
No matched blank-prompt comparison or improved-quality conclusion.

Browser PASS:actual upload/29masks/suggestion appears separately from blank
prompt,explicit adoption,changed-selection blocks old adoption,LaMa disables
suggestion,EN/VI retains text,actual SD completion and zero console errors.
Viewport screenshot local artifacts/phase1c-vlm-ui.jpg;full-page capture failed,
viewport fallback succeeded. Not a private capture. Live8765 source now this
branch;restart done only after active jobs checked. Logs phase1c-server/vlm-*.

Exact checks:original .venv-moge2/Scripts/python.exe scripts/doctor.py PASS;
.venv-defurnish/Scripts/python.exe -m pip check PASS;
python -m unittest discover -s tests -v:67PASS;
node --check services/api/visual_demo/static/phase1c/app.js PASS;
python scripts/check_repo.py and --staged,git diff --check PASS before commit.
python scripts/validate_phase1c.py --data-root <data> --jobs
 d27c2a7a7ad14b75b01536d32c66515b cecf321077624d3e81912cdab74d99e7
 --report research/experiments/phase1c-005/browser-validation.json --task PHASE1C-005
PASS. All6public run hashes/metrics are portable;binary storage/Mac transfer
not configured or validated. macOS/GPU support NOT RUN. Final branch pushed and
remote tip verified in completion message. Next:owner review,broader same-mask/
seed comparison and potentially separately surveyed stronger model if justified.
