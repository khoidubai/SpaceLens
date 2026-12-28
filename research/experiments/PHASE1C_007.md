# PHASE1C-007 — Five-model execution protocol

Owner explicitly authorizes trials of ObjectClear,SDXL Inpainting,FLUX.1 Fill dev,
Qwen3-VL2B and Qwen3-VL4B Q4_K_M. No training or replacement of working1A/1B/1C.
Pinned source/weight metadata:phase1c-007/source-audit.json. FLUX official file
probe returns401 GatedRepoError with current authorization;no gate accepted,
weights fetched from mirrors or unsupported quantization substituted. Access
block is not a GPU OOM measurement. See access.json.

Windows11,Python3.12.10,RTX4060 Laptop8188MiB,driver621.14,32GiB system RAM.
Existing unchanged .venv-defurnish Torch2.7.1+cu128,Transformers4.57.3,Diffusers0.35.2,
Accelerate1.12 imports ObjectClear and SDXL. No dependency upgrade needed. Qwen4B
uses portable official llama.cpp b13742 Vulkan binaries;release SHA checks and
archive CRC retained. Runtime is local-only and temporary server terminated after
run. C++ memory is sampled whole-board,not a fabricated PyTorch allocation peak.

## Cases and explicit configurations

Public official Desk single image,PNG SHA
`e383b9b2a3607e631be7e0655252218fc4751960dba52472d1a6d9708f0bfcf0`.
TV20 from prior frozen desk-tv20 case;all29objects20 from actual1C removal
82fdfe576a82484294228f9a9631f4be. No owner-private captures in this pilot.
Masks remain1280x960 with20working-pixel dilation. All primary profiles use
512long-edge (512x384),not full phone resolution. This is below recommended
native detail for SDXL and ObjectClear(short-edge512);report that limitation.
Any larger/smaller resolution is a distinct named run,never silent OOM fallback.

SDXL:FP16,20steps,guidance8,strength.99,seed73,explicit CPU component offload,
VAE slicing/tiling. Positive empty-room/orange-wall prompt and negative contents.
ObjectClear:official pristine source c052d91ecd8772744a5ab97527441c813ab83009,
FP16,20steps,guidance2.5,seed73,AGF enabled,native removal task text,explicit
CPU component offload and VAE slicing/tiling. No forced identical prompt across
architectures. Safetensors SHA and parameter-header coverage checked. Official
CLIP image encoder intentionally discards text-tower weights;report unused keys.

Raw native prediction preserved. Strict composite uses exact same working mask
and original pixels outside. ObjectClear native AGF/effect removal can change
regions beyond this hard mask;evaluate its saved raw output separately rather
than claiming the strict wrapper demonstrates all native effect-removal benefits.

Qwen2B:native official safetensors,BF16,SDPA,greedy128new tokens,single512image,
strict loading diagnostics. Qwen4B:official Q4_K_M language weights and Q8 vision
projector,all GPU layers requested,context2048,greedy128new tokens,single512image.
Both receive the same empty-room prompt-writing task and full image;VLM ignores
mask (explicitly recorded). No unmeasured claim of better instructions/geometry.

## Measurement and failure accounting

GPU work sequential under existing cross-process lease. Each fresh process/run
stores stage/worker time,hashes,actual outputs,CPU RSS and0.5s+query-overhead
whole-board samples. Torch stages separately report allocated/reserved peaks;
native C++ cannot share those counters. Native request time includes vision
encoding/decoding;do not compare as identical timing scope or repeated averages.
All failures remain visible. No ground-truth accuracy or hidden room dimensions.

Official native downloads encountered Windows curl TLS/revocation/connection
errors. Switched to standard Python HTTPS with certificate verification intact;
no insecure TLS flags,security settings or license gates bypassed. Completed
chunks retained;each final publisher LFS/release SHA checked before execution.

Payloads under ignored models/phase1c007-* and artifacts/phase1c007. Source,
small metrics/manifests and final handoff are portable;binary transfer not yet
configured. Existing environments and original viewer/editor drafts untouched.

## Interim actual VLM results (historical checkpoint;final results below)

Native Vulkan release verified,explicit Vulkan0+projector and fit off.37/37layers
GPU offload confirmed. First native attempt failed offload-log validation despite
returning text;kept as failed. More verbose authenticated loopback rerun verified
hardware execution;auth and image payloads are redacted from local logs. Slow
partial CUDA runtime downloads stopped/preserved,not represented as CUDA runs.

Shared v2 instruction asks for the final empty architectural room's visible
colors/materials,not a list of removal objects. Both actual models produce more
useful material/light context than previous tiny-model pilot,subject to manual
review. Single public scene only,no accuracy metric. Qwen2B describes orange left
wall,neutral right wall and gray carpet. Qwen4B is more concise but mentions a
door and generic structural preservation;opening/material claims remain unverified.

| V2 actual model | Inference/request(s) | Output tokens | GPU memory scope |
| --- | ---: | ---: | --- |
| qwen2b |11.0547 |84 |4.0387GiB peak Torch allocation |
| qwen4b |1.2883 |59 |4.7842GiB sampled whole board;not allocation |

These timing/memory scopes differ. Native shader cache was already exercised;
output lengths/backends/precision differ. No speed or memory ranking. Native
first cold request took longer and is preserved. Initial VLM runs are development
trials;v2 runner source fingerprint and published source244d96f are recorded.
Legacy VLM profile labels contain steps20 from the shared CLI;diffusion steps
are not used for VLM generation (greedy128max tokens,actual counts above).

No new candidate promoted into the working1C selector. Existing app remains
unchanged while model feasibility/quality evidence is collected.


SDXL common512 TV/all runs and a distinct1024x768 all-object run completed on8GB.
512 raw/strict outputs regenerate objects and show blur/seams;1024 sharper but
still furniture-like contents. Memory feasibility is separate from empty-room
quality. One additional explicitly named surfaces-v2 prompt tests positive text
containing only desired architectural surfaces and an expanded negative list;
original prompt/settings/output remain unchanged. Native strength.99 remains
first;any strength1 trial is a distinct declared configuration,not silent retry.
This is exploratory conditioning,not a claim a larger model already solved removal.


SDXL additional probes:1024x768 native-detail profile completed without OOM,
then surfaces-v2 positive-only architectural text atstrength.99,and a distinct
strength1.0 full-noise trial. All use fixed original image/mask/seed20steps. These
are exploratory configurations,not pooled measurements or evidence the model
already achieves clean-room quality. Original lower-resolution failures retained.
ObjectClear preparation resumed after a short ranged HTTP response;incomplete
parts never accepted and final full publisher SHA still required before inference.

## Final actual results — supersedes preparation status above

Four candidates executed on RTX4060 Laptop8GB. FLUX remains HTTP401 gated,
not run. All four accessible model bundles now downloaded and publisher-SHA
verified. Status:ready_for_handoff;FLUX execution criterion remains blocked.
Existing1A/1B/1C and baseline environments unchanged. No new UI model promoted.
No dependency installation:reused unchanged isolated .venv-defurnish.
ObjectClear S-Lab1.0 research/noncommercial constraints remain applicable.

15actual attempts:12completed,3failed. Five VLM attempts,five SDXL attempts,
five ObjectClear attempts. FLUX access probe is not an inference attempt.
Same public scene and frozen working masks throughout;no ground truth/accuracy.
All-object mask covers52.7598% of image. Raw outputs and strict composites
reviewed separately;hard composition accentuates resizing/color seams.

| Run | Inference(s) | Worker(s) | Torch peak GiB | Sampled whole-board GiB |
| --- | ---: | ---: | ---: | ---: |
| sdxl-tv-512-001 |19.4581 |47.4276 |5.1290 |7.2100 |
| sdxl-all-512-001 |17.0880 |41.9292 |5.1290 |7.1055 |
| sdxl-all-1024-001 |23.7729 |48.6259 |5.2914 |7.4922 |
| sdxl-all-1024-surfaces-v2-s099-001 |23.4673 |43.9577 |5.2914 |7.5098 |
| sdxl-all-1024-surfaces-v2-s100-001 |23.2907 |41.9167 |5.2914 |7.5244 |
| objectclear-tv-512-003 |21.0419 |45.0962 |5.5301 |7.5283 |
| objectclear-all-512-003 |9.7836 |32.5943 |5.5301 |7.4912 |
| objectclear-all-short512-004 |20.5388 |45.3599 |5.6806 |7.4121 |

SDXL fits8GB without OOM,but regenerates black fixtures,posters,desks/chairs or
cabinets. Higher resolution is sharper,not reliably empty;positive-only text
and full-noise strength1 do not solve this scene. ObjectClear removes the TV
and much of the desks,opening floor,but leaves/generates frames/chairs,wall
artifacts and inconsistent fills. Neither yields a reliable clean empty room.

ObjectClear follow-up uses official short-side512/BICUBIC/ceil16 resize688x512,
not common512x384.20steps,seed73,CFG2.5,AGF retained. Original common profile
results preserved. Official-size output still contains chairs/clutter.

ObjectClear failure001:CPU/CUDA mismatch under model offload. Failure002:
pinning VAE alone does not fix CPU input placement. Both retained with partial
metrics,not usable completed inference durations. Successful compat-v3 copies
the pinned licensed pipeline locally,replaces its single
`device = self.unet.device` with `device = self._execution_device`,and keeps
VAE resident on CUDA while large modules offload. Original vendor and weights
unmodified;original/compatible SHA recorded. Explicit compatibility adaptation,
not pristine upstream execution. Legacy stage label in short512 run says long512;
profile,resize_profile and inference_size identify actual688x512 settings.

Final VLMv2 worker time:Qwen2B33.4276s,Qwen4B12.0574s. Native request/torch
inference scopes,backends,quantization,output lengths and shader warmth differ;
no speed ranking. More descriptive context is observed,not measured inpainting
quality improvement. Qwen4B mentions an unverified door;review text before use.
No new candidate has been connected to the app or promoted over current default.

Initial native4B attempt failed GPU-log validation despite actual returned text;
explicit verbose Vulkan0/projector/fit-off retries confirmed37/37layers GPU.
Early v1 trials were development snapshots;initial Qwen2B lacks runner hash.
V2 VLMs reference published244d96f plus runner hashes. Later SDXL/ObjectClear
reference9d8f22d plus exact then-dirty runner hashes. These are development
feasibility trials,not clean-source repeated benchmark averages.

Local artifacts/phase1c007/report.html shows input,mask,raw,composite,text and
failures. validation.json contains real metrics/settings/output hashes.
Weights/runtime/raw outputs stay ignored;no binary upload or shared store.
All completed outputs validated;outside-mask equality is correctness,not accuracy.
No new UI/browser E2E claimed. Existing app remains unchanged.

Next:owner reviews actual outputs. FLUX needs normal authorized account access
before a future distinct run;no license acceptance or alternate mirror used.
Before UI promotion,use more real scenes and a separate paired VLM-to-inpainting
quality evaluation. Do not promise hidden-background truth or replace defaults
from memory feasibility alone. Exact checks/resume:PHASE1C-007-windows-01.md.
