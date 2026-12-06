# VISUAL-001 — local visual demo implementation checkpoint

- Date: 2026-12-06, Asia/Taipei.
- Status: in_progress; owner windows/codex.
- Branch: feat/windows/phase1-visual-demo; base b7d8826.
- Scope: explicitly requested local FastAPI + Three.js demo using the existing
  MoGe-2 adapter, weights and real artifacts. No project reinitialization.

Implemented upload validation, bounded single-GPU worker jobs, both full and
simplified outputs from one inference, actual partial room JSON, local export,
cached Three.js modules with integrity checks and interactive geometry controls.
Runtime dependencies were added in .venv-moge2, leaving the baseline lock intact.
The demo has no fake reconstruction payload or external inference/CDN runtime.

Next validation: CPU/API tests, real photo upload/inference/export through the
live server, then Windows browser 3D controls and downloads. Results remain
pending until actual execution. Final handoff will include URL/start-stop details,
exact checks/results, limitations and the final source commit reference.
