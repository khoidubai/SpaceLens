# Phase1C — Single-image object segmentation and removal

## Current model selectors — PHASE1C-008

Owner explicitly requests usable tested models,not offline reports only.
Refresh `/phase1c` after updating/restarting the server. The removal selector
now includes callable experimental ObjectClear and SDXL alongside existing SD
and LaMa. SD remains the default. FLUX is disabled with its official HTTP401
access explanation;PowerPaint retains its earlier held state. Experimental
labels inform review;known quality limitations do not hide callable models.

The separate Background suggestion AI selector offers SmolVLM,Qwen3-VL2B and
Qwen3-VL4B-Q4. UI defaults to Qwen2B when available;old API callers still default
to SmolVLM. Flow:upload -> Detect & segment -> select objects/all -> choose SD
or SDXL -> choose VLM -> Suggest -> editable automatic prompt -> Remove ->
download. VLMs exit before removal;GPU work stays sequential. Qwen sees the full
512px image,not the selected mask. Text is a desired-background hypothesis;
unseen structure and dimensions are unknown. The400character draft explicitly
combines empty-room intent and bounded actual model text,not raw output alone.

ObjectClear uses its own fixed removal instruction,so background text and the
Suggest button are disabled while it is selected;selected masks still apply.
SDXL accepts the editable text. ObjectClear official short-side512/ceil16 resize,
20steps/CFG2.5/AGF uses the measured compat-v3 local pipeline copy and resident
CUDA VAE. SDXL long-edge1024,20steps/CFG8/.99 strength uses CPU offload. Both
reuse unchanged .venv-defurnish and SHA-verified PHASE1C-007 weights. There are
no silent precision/resolution retries or synthetic outputs. Raw native output
and hard-mask final result are saved separately;only final outside-mask pixels
are exactly preserved. Native raw artifact is explicitly allowlisted.

GET `/api/phase1c/models` includes supports_prompt;GET `/api/phase1c/vlm-models`
reports VLM runtime availability. Remove model adds objectclear/sdxl/flux-fill;
unavailable FLUX returns503. Suggest accepts optional model smolvlm/qwen2b/qwen4b.
No remote uploads.4B requires the verified local Windows Vulkan runtime and
official Q4/Q8 weights;temporary authenticated loopback server is shut down
after each worker. Native peak Torch allocation is null;sampled whole-board
VRAM is shown separately. Existing1A/1B and their drafts remain independent.

Below is historical implementation evidence. Statements limiting text to SD or
listing only SmolVLM are superseded by this section. See PHASE1C-008 handoff for
actual browser/GPU validation. Known generation artifacts remain;the selector
does not claim these models recover verified hidden architecture.

Owner-authorized14December2026. Open **http://127.0.0.1:8765/phase1c**.
This is a separate2D workflow;1A remains the manual editor and1B remains its
existing reconstruction/proposal page. No room geometry or dimensions are inferred.

## Use

Latest model update:PHASE1C-003 adds a removal-model selector. SD-ControlNet
remains default;LaMa is selectable as experimental. PowerPaint v2.1 fits the
tested8GB profiles but is disabled pending quality review. Refresh this page
after updating server/source. Model choice applies after segmentation;it does
not change the detector or SAM masks. Both new runtimes are separate;setup and
real matched20px measurements are in
[PHASE1C_003](../research/experiments/PHASE1C_003.md).

1. Upload one JPEG/PNG. Existing upload limits apply:20MiB,50MP,minimum32px,
   aspect ratio1:2–2:1. Convert phone HEIC to JPEG first.
2. Click Detect & segment. GroundingDINO proposes objects;SAM2.1 creates a
   separate binary mask for each accepted box. Default interior vocabulary covers
   common furniture and objects. Optional English categories are separated by
   periods,for example `chair . table . air conditioner . painting .`.
3. Click a colored object in the photograph or its checkbox. Multiple selections,
   Select all and Clear selection are supported. At overlapping masks,the smallest
   mask receives the image click;use checkboxes to select a larger mask.
4. Review selection and optional mask expansion0–20pixels,then Remove selected
   objects. Only the union of selected masks plus expansion is sent for removal.
5. Compare original/masks against the actual model result;download result PNG
   or removal mask. Outside-mask pixels remain exactly unchanged at working size.
   Use result as new input to upload the generated result for another cycle;
   remember that generated content remains inferred.

Images are orientation-normalized and downscaled to maximum1280px without crop.
Masks and PNG exports share that working resolution,not the full phone capture
resolution. Diffusion runs at long edge512 and is composited back into the
working image. Detection scores are model confidence,not measured accuracy.
Review objects visually:misses,duplicates,merged masks and incorrect labels remain
possible. Maximum64proposals;zero/oversized(>=75%image) masks are rejected.
There is no claim to detect every object or automatically empty an entire room.

## Runtime and interfaces

The original/default path reuses verified local GroundingDINO-Tiny,SAM2.1-Hiera-Tiny and SD1.5-inpainting
with Canny ControlNet from `.venv-defurnish`. PHASE1C-003 separately adds the
two runtimes documented above;no training. SegFormer union masks used in older3D pilots are not used for instance
selection here. Component pins/licenses/Windows lock remain in
`configs/defurnishing.json`, `environments/windows/defurnishing/` and prior survey.

`POST /api/phase1c/segment`:input_id,threshold(.1–.8),optional categories.
`POST /api/phase1c/remove`:completed segmentation_id,selected_ids,grow(0–20).
Optional `model` is `sd-controlnet` (legacy default),`lama`,or `powerpaint`.
`GET /api/phase1c/models` reports current registry/local availability. Disabled
or unavailable candidates cannot be submitted. New adapters use their own
interpreters and verified manifests;no change to the SD inference branch.
Both return202 durable job IDs. Poll `GET /api/phase1c/jobs/{id}` for status,
objects and measurements. Artifact route serves only a fixed image/JSON allowlist.
Shared in-process GPU lock and cross-process lease serialize inference with Lab
and baseline workers. Runtime absence,failure and restart interruption are explicit;
there is no mock fallback or silent resolution/precision retry.

Named final removal profile:v2,35steps,seed73,guidance9,ControlNet0.6. Selected
labels enter the negative prompt;guidance edges inside the removal mask are zero.
The shared inpaint helper gains optional per-view text prompts;its default texts
and historical profiles remain unchanged for old callers. Inferred filling may
still redraw unwanted objects. Initial25step pilot is retained separately.

## Actual validation snapshot

The following snapshot is historical PHASE1C-001. Later PHASE1C-003 measured
six matched real runs and separately completed browser LaMa selection,20px
removal and both downloads. Public TV output improves removal with LaMa but
continues poster texture incorrectly;PowerPaint invents contents. No model
recovers verified hidden architecture. See the newer report above.

RTX4060 Laptop8GB,Windows11,Python3.12.10.8actual GPU jobs on one official Desk
photograph:3segmentations and5removals. Official4032x3024 input became1280x960.
All3segmentations accepted29proposals;this is not a count of verified real objects.

| Measured run | Worker total(s) | Inference(s) | Peak allocated(GiB) |
| --- | ---: | ---: | ---: |
| Browser segmentation |9.460 |0.637DINO +1.938SAM |1.4004 |
| v1 TV removal |16.203 |5.894 |3.1778 |
| v2 TV removal |15.360 |6.717 |3.1778 |
| v2 small picture removal |15.559 |6.685 |3.1778 |
| v2 two pictures removal |15.354 |6.716 |3.1778 |

Worker totals include imports,queue,normalization,hash/model loading,inference
and PNG exports. Initial cold segmentation took60.556s;another warm API run8.889s.
These are individual observations,not repeated performance or accuracy benchmarks.
No OOM. Final two-picture PNG1,431,906bytes. Peak is PyTorch allocation,not sampled
whole-board VRAM. Exact raw values/hashes are in
`research/experiments/phase1c-001/validation.json`.

Observed quality:small selected pictures disappear with some soft rectangular
texture seams;unselected TV and furniture remain intact. TV removal is a failure
case:both profiles recreate object-like forms. v2 is a selectable-object profile,
not an established quality winner. No ground truth accuracy is reported.

Actual browser QA:upload,29colored masks,canvas TV selection,checkbox selection,
all/clear,single/multiple removal,EN/VI,result/mask downloads and empty console
error log.63Python tests PASS. Eight export checks independently validate binary
instance masks,exact selected/dilated mask union and unchanged outside pixels.
Actual screenshot:ignored `artifacts/phase1c/phase1c-ui.jpg`. Jobs and all raw
PNG/mask/JSON/metrics are under `artifacts/phase1c/{id}/`;no payload committed.

## Restart and next work

Use the existing demo interpreter with `scripts/serve_visual_demo.py --data-root
<existing-data-checkout> --port 8765`;only one server per data root.1C workers use
the isolated defurnishing interpreter automatically. Source/static code comes
from the active source checkout. Refresh1A to see its1C navigation link.

UI state currently lives in the open tab;reload starts an empty view,while local
job artifacts persist. Run/job IDs in the tracked validation record support agent
handoff. Next:owner room captures,reviewed recall/mask quality and targeted removal
quality experiments. The automatic empty3D room target remains unfinished.

## Background description

Optional English background text (400characters) conditions SD-ControlNet only.
Describe intended wall/floor material,color and lighting,not the object to remove.
Blank retains original prompt. LaMa has no text conditioning;input disabled and
API rejects nonempty text for unsupported models. Effective positive/negative
prompts remain in local metrics for reproducibility. Description is a user
hypothesis;no measured quality improvement or hidden-background accuracy claim.
No VLM has been added. Refresh page after updating server.

## Local VLM suggestions

Select objects and SD-ControlNet,then Suggest background with AI. A separate
SmolVLM-256M job crops a context region around the selected boxes and describes visible
surrounding surfaces. Read the suggestion,click Use this description and edit
before Remove. It never auto-runs inpainting. Selection changes invalidate adoption
of old suggestions. Suggestions are uncertain;hidden background remains unknown.

Official Apache2 checkpoint HuggingFaceTB/SmolVLM-256M-Instruct,revision
`d039ab0d4b9311b617e8ffec1d06c8464364aeb3`. Preparation script
`prepare_small_vlm.py --data-root <existing-data-root>` uses existing
`.venv-defurnish` (Torch2.7.1+cu128/Transformers4.57.3),with no dependency changes.
Models stay under ignored models/smolvlm-256m;publisher LFS SHA verified.
Inference is offline,no remote code,no API/image upload. BF16,eager,single512px
image,no splitting,three greedy32token questions. Strict checkpoint diagnostics checked.
`POST /api/phase1c/suggest` accepts completed segmentation_id and selected_ids;
returns a durable job with metrics/background_suggestion. Shared GPU lock and
cross-process lease retained;worker exits before SD removal. Model is not resident
beside inpainting. Job metrics store raw text and review suggestion locally.

Final conditioning uses three simple VQA questions (wall color,floor,lighting). Answers without the requested surface keyword or mentioning furniture are excluded from the adoption draft;all raw answers remain local. This conservative filter is not a semantic accuracy guarantee. The public Desk draft retains wall color;floor/lighting answers are unsuitable. Initial red-box/free-caption trials are retained and not represented as final quality successes.

## Updated empty-room prompt flow (PHASE1C-006)

Supersedes the earlier Use step:Suggest background automatically fills the editable
Desired background field with fixed empty-room intent plus filtered VLM context.
Review/edit if desired,then Remove. No automatic inference removal. Select all
for all detected objects;only masked pixels change and missed objects can remain.
Changing selection clears untouched generated draft;manual edits remain. Custom
SD prompt takes priority before a short same-room perspective suffix. Raw VLM
answers,observed context and prompt-composition provenance remain in job metrics.
This changes prompting/interaction,not the pretrained VLM or proven image quality.
