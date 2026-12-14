# MVInpainter-F256 isolated native Windows pilot

Python3.12.10, RTX4060 Laptop8GB. This is an inference compatibility port, not
the author's original Linux/CUDA11.8 environment. Never install into existing
MoGe/MapAnything/defurnishing environments. No training or new app integration.

From the source checkout, set `$dataRoot` to the existing ignored data checkout.
On a fresh machine, create a local data root and restore verified artifacts first.

```powershell
py -3.12 -m venv "$dataRoot/.venv-mvinpainter"
$mvPython = "$dataRoot/.venv-mvinpainter/Scripts/python.exe"
& $mvPython -m pip install setuptools==75.8.0 wheel==0.48.0
& $mvPython -m pip install --no-build-isolation -r environments/windows/mvinpainter/requirements.lock
& $mvPython -m pip check
git clone https://github.com/ewrfcas/MVInpainter.git "$dataRoot/.cache/vendor/MVInpainter"
git -C "$dataRoot/.cache/vendor/MVInpainter" checkout --detach 323d7f6ce3f73b0f263eb7f07dc48aefa6f27f34
& $mvPython scripts/prepare_mvinpainter.py --help
```

Use the preparation script's data-root argument to download/hash-check/extract
the released F256 archive and official RAFT checkpoint. Restore the prior
verified SD1.5 base at `models/defurnishing/inpaint` read-only, including its
verification manifest (see PHASE1B-003). The full MV checkpoint strictly restores
UNet, motion, LoRA and learned text weights; redundant base-UNet/AnimateDiff
downloads are unnecessary. Safety checker remains enabled. No access keys needed.

The lock is an actual successful Windows freeze; macOS has not been validated.
MMCV1.7.2 pure Python is intentional. No compiled `mmcv-full` substitution:
`mmflow_compat.py` makes an isolated RAFT-only registry copy, retains real
PyTorch correlation/flow, and logs hashes. The pristine vendor is checked by Git;
a runtime source copy adds two RHS clones for PyTorch2.7 overlapping writes.
Resolved scheduler defaults and every compatibility hash are recorded per run.
Do not present this as an unmodified official CLI run.

Initial build isolation failed on missing `pkg_resources`; preinstalling the
pinned setuptools/wheel and `--no-build-isolation` resolved it in this new env.
Never change a profile silently after OOM. Use a fresh output directory for every
attempt. The shared GPU lease prevents simultaneous reconstruction work.

See [pilot report](../../../research/experiments/PHASE1B_004.md) for exact commands,
measured profiles, comparison limits and component-specific license constraints.
