# PHASE1-001 — baseline implementation checkpoint

- Date: 2026-12-06, Asia/Taipei.
- Status: in_progress; this is a reproducible code checkpoint before the GPU run.
- Writer: windows/codex; branch: feat/windows/phase1-moge2; base: bc55a57.
- Remote state: initial main exists at origin; task branch not pushed yet.
- Ownership: remains windows/codex through execution and final handoff.

Implemented official model review, pinned MoGe-2 source/weights, isolated Windows
CUDA dependency lock, reusable adapter, geometry/export pipeline, CLI and tests.
Preserved the scaffold. Scope authorization is ADR-0004. Official indoor photo
and checkpoint payloads are ignored; manifest checksums are tracked. The sample
is distributed in the MIT-licensed official repository, without separate photo
attribution; do not infer independent redistribution rights from that fact.

Executed setup: Python 3.12.10, torch 2.7.1+cu128, torchvision 0.22.1+cu128,
CUDA runtime 12.8, RTX 4060 Laptop, capability 8.9. `pip check` PASS;
`.venv-moge2/Scripts/python.exe -m unittest discover -s tests -v` PASS (23 tests).
`python scripts/prepare_moge2.py` downloaded and verified official model/sample.
No product benchmark or GPU inference result is claimed in this checkpoint.

Next: run `scripts/reconstruct.py` with the official sample into a new ignored
artifact directory, inspect actual exports, measure/repeat the baseline, then
implement the experimental partial room module. Complete root memory and a new
handoff with actual results before transfer to macOS. No mobile deployment.
