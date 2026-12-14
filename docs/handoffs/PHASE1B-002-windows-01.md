# PHASE1B-002 — Pretrained automatic room defurnishing survey

- Date/time and timezone: 2026-12-14, Asia/Taipei.
- Status: done, survey only. Corrected1B implementation remains pending.
- Writer: windows/codex.
- Branch: codex/phase1b-pretrained-survey.
- Base commit: ae6d4760dd0c1cc54de05c64a9680248475055c2.
- Resume reference: final commit supplied by pushed branch tip/completion message.
- Remote state: origin fetched; base matches published scope correction. Final
  branch push and exact tip are verified after commit, reported outside it.
- Next writer: unassigned; claim PHASE1B-003 on a new branch after stack acceptance.

## Goal and changes

Owner requests pretrained code/weights/license/RTX4060 8GB survey and a1B proposal.
Full automatic completed/textured empty3D output supersedes a simple-material-only
endpoint.1A, raw reconstruction, baseline environments and running server unchanged.

Added research/survey/PHASE1B_PRETRAINED.md and
research/survey/phase1b-pretrained-source-audit.json. Updated AGENTS.md,
PROJECT_CONTEXT.md, PROGRESS.md, TODO.md, DECISIONS.md (ADR-0013), docs/PHASE1B.md
and research/survey/README.md. No model/app code or dependency/lock change.

Survey: Matterport website trees/releases, MVInpainter-F, SeeingThroughClutter,
NeRFiller, SPIn-NeRF, ProPainter and practical segmentation/inpainting components.
Proposed stack retains actual geometry and adds small segmentation plus
geometry-guided SD1.5/one ControlNet; MVInpainter is conditional. Texturing and
cross-view coherence are required goals, not already implemented capabilities.
No complete inspected stack has verified8GB execution. Six pinned checkpoint
HEAD requests returned200 without downloading payloads; metadata lists source
revisions, disk bytes and publisher hashes. This is not downloaded-byte validation.

## Validation

Windows11/AMD64, Python3.12.10 via original checkout's
`.venv-moge2/Scripts/python.exe`; managed phase1a source worktree preserves original
checkout's user-modified PPTX. Required commands use that interpreter when absent
in the worktree:

- `python scripts/doctor.py`: PASS, infrastructure only.
- `nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version --format=csv,noheader`:
  RTX4060 Laptop,8188MiB total,681MiB used at observation,driver621.14.
- `Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory`:
  34,124,718,080 bytes. Read-only snapshots, not inference peaks.
- Public API/source/HEAD audit: complete, see tracked JSON. Initial two source
  lookups mixed HF/GitHub revision namespaces; corrected pinned fetches succeeded.
  SPIn-NeRF LICENSE.md found after incorrect filename lookup. These survey lookup
  errors are recorded and do not indicate unavailable model checkpoints.
- `python scripts/check_repo.py`: PASS,232 tracked/unignored files.
- `python -m unittest discover -s tests -v`: PASS,52 tests. Existing nonfatal
  Starlette/httpx TestClient deprecation warning remains.
- `git diff --check`: PASS.
- `python scripts/check_repo.py --staged`: PASS,10 explicit survey/memory files.
- `git diff --cached --check`: PASS.

NOT RUN: new GPU inference, package installation, payload hash verification,
browser E2E, macOS or full-room quality test. No task requires a server restart.

## Remaining work and blockers

Survey is complete; implementation is not. Stack acceptance, binary verification,
isolated import/GPU feasibility and real-scene geometry/appearance evaluation are
next. MVInpainter legacy dependencies and8GB fit unverified. Matterport inspected
repositories contain website assets, no usable inference/checkpoints. SegFormer,
SPIn-NeRF, ProPainter, diffusion and third-party weights have distinct license
conditions; see source-linked report. No private capture or external photo upload.
GitHub CLI is unavailable (`Get-Command gh` returned no executable); no PR was
created by this task. Published branch can be reviewed/opened as a draft PR later.

## Resume steps

1. Fetch this branch, read AGENTS/root memory, ADR-0013 and scoped survey; inspect
   status and source audit. Do not resume from the older original checkout's docs.
2. Obtain owner acceptance of a concrete proposed stack before installation.
   Claim PHASE1B-003, make an isolated branch and pin source/weights/dependencies.
3. Execute named fixed segmentation and diffusion pilots sequentially under the
   existing host GPU lease. Record load/offload/processing/export timing, actual
   peaks and failures. Optional MVInpainter256px2/4-view configuration is untested.
4. Implement automatic architecture/contents separation, geometry completion and
   coherent texturing; inspect raw versus empty3D on genuine permitted inputs.
   Hidden predictions remain inferred. Four photos do not establish full coverage.
5. Keep1A page/draft intact. Export clearedGLB and provenanceJSON; separate1B tab,
   independent editor copy only if representable or explicit user approximation.
