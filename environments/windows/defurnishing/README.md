# Isolated defurnishing GPU pilot

Windows Python3.12.10,RTX4060 Laptop8188MiB. Install requirements.lock into a
new `.venv-defurnish` only; never change MoGe/MapAnything/Lab environments.
Pinned model revisions/profile: configs/defurnishing.json. Download/verify with
scripts/prepare_defurnishing.py and an explicit --data-root when source and data
checkouts differ. Binaries stay ignored under models/defurnishing/.

Actual local inference uses Transformers image implementations, so no SAM2 C++
extension/WSL installation is required for this tested image profile. It does not
establish sparse-photo tracking,video or macOS support. SD runs FP16,512px long
edge rounded to8,batch1,one Canny ControlNet,model CPU offload and VAE slicing.
Profile v2 is a separately named configuration; no automatic fallback.

Research-only model/license provenance is recorded in PHASE1B_PRETRAINED.md.
Do not redistribute binaries as if every component had an unrestricted license.
`pip check` and all recorded GPU profiles passed dependency/memory checks;
**generated empty-room quality failed**, so the stack is not enabled in1B.
See research/experiments/PHASE1B_003.md and handoff for exact commands/results.
