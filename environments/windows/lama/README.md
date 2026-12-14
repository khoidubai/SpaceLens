# Isolated LaMa inference runtime

Executed on Windows11,Python3.12.10,RTX4060 Laptop8GB. Separate `.venv-lama`;
never install this lock into an existing reconstruction/segmentation runtime.
`requirements.in` is the direct declaration;`requirements.lock` is the actual
successful freeze. `pip check` passed. CUDA/cuDNN libraries follow the wheel.

From a data checkout (or replace relative data paths explicitly):

```powershell
py -3.12 -m venv .venv-lama
.\.venv-lama\Scripts\python.exe -m pip install --extra-index-url https://download.pytorch.org/whl/cu128 -r environments/windows/lama/requirements.lock
.\.venv-lama\Scripts\python.exe -m pip check
git clone https://github.com/advimman/lama.git .cache/vendor/LaMa
git -C .cache/vendor/LaMa checkout 786f5936b27fb3dacd2b1ad799e4de968ea697e7
```

Obtain `big-lama.zip` from the original author-linked
[Drive folder](https://drive.google.com/drive/folders/1B2x7eQDgecTL0oh3LSIBDGj0fTxs6Ips),
file ID `11RbsVSav3O-fReBsPHBE1nn8kcFIMnKp`,into `models/lama/`.
Original381,428,720bytes,locally measured SHA256
`d7161bba4d68b438f9fa7f09dcb750a223804c300c68d214a5e0be16251fba8d`.
There is no inspected publisher SHA;this distinction is retained in the manifest.

```powershell
.\.venv-lama\Scripts\python.exe scripts/prepare_removal_models.py --data-root . --model lama
```

Adapter verifies pristine source revision and all extracted SHA256s every run.
It builds the official FFC generator from YAML and strictly restores every
generator key. Discriminator/training-only keys are counted/excluded explicitly.
Use FP32 at512long edge (both dimensions multiple8);no unsupported halfFFT.
Legacy checkpoint carries real OmegaConf/Lightning metadata. Torch restricted
`weights_only=True` uses a small explicit real-type allowlist;no unrestricted
pickle or placeholder classes. Initial rejected load remains in pilot records.

Source Apache2;retain upstream checkpoint provenance/terms separately. No weights
or private captures in Git. macOS/GPU support is not validated by this Windows run.
See [actual experiments](../../../../research/experiments/PHASE1C_003.md).
