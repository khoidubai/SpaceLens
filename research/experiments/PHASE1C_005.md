# PHASE1C-005 — Local background VLM

Official SmolVLM-256M-Instruct Apache2 checkpoint at
https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct
revision d039ab0d4b9311b617e8ffec1d06c8464364aeb3. Windows11,RTX4060 Laptop8GB,
Python3.12.10,Torch2.7.1+cu128,Transformers4.57.3. Reuses unchanged defurnishing
runtime. No new environment dependencies or1A/1B changes. Model payload513028808
bytes,publisher SHA verified;all pinned config/tokenizer hashes in validation.

4actual public Desk VLM trials:initial red-box instruction failed semantically;
free caption and raw3question answers mention furniture. Final context-crop,
single512 BF16/eager,three greedy32token questions plus conservative adoption
filter retains The wall is orange. Floor/lighting answers omitted as unsuitable.
This is useful narrow context assistance,not a reliable full background estimator.
Raw answers retained;no mocked replacement or verified hidden-background claim.

| Actual browser stage | Inference(s) | Worker(s) | Peak allocated(GiB) |
| --- | ---: | ---: | ---: |
| VLM3questions + draft |4.9775 |15.8809 |0.6521 |
| SD with adopted draft,20px |11.0248 |26.0977 |3.1778 |

Worker includes imports,queue,hash/load,inference and exports. Single observations,
not averages. No OOM. VRAM is peak PyTorch allocation,not total board memory.
No automatic VLM-to-inpaint execution:review,Use and edit first. Actual browser
upload/segmentation/adoption/stale-selection guard/language/LaMa-disable/removal
PASS.67Python tests,JS syntax and2actual artifact validations PASS. All outside
mask pixels exactly preserved. No blank-prompt matched comparison or accuracy
measurement. Do not claim removal quality improved. Screenshot local public
artifacts/phase1c-vlm-ui.jpg. Raw suggestions remain local for private photos.

See phase1c-005/validation.json,phase1c-005/browser-validation.json,
PHASE1C_SMALL_VLM.md and PHASE1C-005-windows-01.md for exact sources,profiles,
commands,initial unsuccessful approaches and resume steps. Next:owner review and
broader controlled comparison before expanding automatic context generation.
