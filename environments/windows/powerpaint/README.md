# Isolated PowerPaint v2.1 inference runtime

Executed on Windows11,Python3.12.10,RTX4060 Laptop8GB in `.venv-powerpaint`.
Do not upgrade the original SD,MoGe,MapAnything or MVInpainter environments.
Direct requirements and successful exact freeze are adjacent. `pip check` passed.

```powershell
py -3.12 -m venv .venv-powerpaint
.\.venv-powerpaint\Scripts\python.exe -m pip install --extra-index-url https://download.pytorch.org/whl/cu128 -r environments/windows/powerpaint/requirements.lock
.\.venv-powerpaint\Scripts\python.exe -m pip check
git clone https://github.com/open-mmlab/PowerPaint.git .cache/vendor/PowerPaint
git -C .cache/vendor/PowerPaint checkout 5b4c3d52291709fcec2a1870d987da693fd3549c
.\.venv-powerpaint\Scripts\python.exe scripts/prepare_removal_models.py --data-root . --model powerpaint
```

Pinned [official weights](https://huggingface.co/JunhaoZhuang/PowerPaint-v2-1/tree/5ae2be3ac38b162df209b7ad5de036d339081e33),
approximately9.52GB full bundle,verified against all available publisher LFS
SHA256s. Small-file SHA256s are locally computed at that exact revision.
Runtime also requires the existing verified SD1.5 safety checker/feature extractor
under `models/defurnishing/inpaint`;these remain unchanged and enabled.

Compatibility:official Transformers4.28 tokenizers cannot be installed normally
on Python3.12. Successful isolated profile uses Transformers4.37,Diffusers0.27,
Accelerate0.30.1 and Hub0.25.2. Original learned `P_ctxt/P_obj/P_shape` embeddings
are restored through official TokenizerWrapper/add_tokens,not a resized standard
embedding approximation. Legacy position_ids is checked exactly then retained
as persistent;all learned-text,BrushNet and base UNet keys match. Vendor source
is pristine;adapter records the compatibility step and strict-load diagnostics.

Inference:FP16,512long edge,35steps,seed73,guidance7.5,BrushNet1,UniPC;
official object-removal task tokens. Component CPU offload explicitly includes
both text encoders,BrushNet,UNet and VAE;never call pipe.to(cuda) afterward.
The enabled safety checker returned false flags for both actual cases.

MMEngine's initial dependency resolution upgraded NumPy incompatibly only in
this new env. Explicit NumPy1.26.4/Matplotlib3.10.3/ContourPy1.3.2 pins corrected
it before successful inference;final `pip check` passed. No baseline env changed.

Source MIT;checkpoint card Apache2;underlying SD/RealisticVision model terms
apply separately. Keep bundles local,not in Git. Memory test passed;quality
promotion is held because Desk output invents contents. See
[actual experiments](../../../../research/experiments/PHASE1C_003.md).
