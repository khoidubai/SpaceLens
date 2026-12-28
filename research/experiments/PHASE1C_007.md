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
uses portable official llama.cpp b13742 CUDA12.4 binaries;release SHA checks and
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
