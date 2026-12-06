# Progress

## Current state — 2026-12-06 (Asia/Taipei)

Infrastructure bootstrap (INFRA-001) is complete locally on Windows. Initial
commit and publication remain pending in REMOTE-001. No product implementation
is present and no remote CI result has been claimed.

## Updates

- PHASE1-001 is in progress on `feat/windows/phase1-moge2`, based on `bc55a57`.
  The owner explicitly authorized pretrained MoGe-2 implementation (ADR-0004).
  Official-source review and hardware inventory are recorded under research/.
  Pinned official weights/sample are downloaded and SHA-256 verified. Isolated
  CUDA runtime is available (torch 2.7.1+cu128, capability 8.9); pip check and
  27 tests PASS. Two clean-source GPU runs completed, with exact repeatability
  for depth/points/masks/normals on this GPU. Run 001: 0.646 s inference, 4.097 s
  total, 1.191 GB allocator peak, 390,952 points and a 3.837 MB observed mesh GLB.
  Room estimation returns partial (two wall candidates, dimensions null).
  Final clean estimator/simplification run and local bundle verification follow.
  No existing user implementation was removed.
- Remote facts refreshed: origin is `https://github.com/khoidubai/SpaceLens.git`;
  main already has the initial infrastructure commit. Earlier publication blocker
  below is historical; GitHub protection/CI settings still need verification.

- Changes: separated mobile, API, contracts, ML and research areas; added agent
  startup/completion rules, handoff templates, task branches/ownership policy,
  ignored OS config, offline bootstrap/doctor, staged-content guard, checksum
  tool and Windows/macOS/Linux infrastructure CI definition.
- Validation: Python 3.12.10 / Git 2.56.1.windows.1 on Windows 11 AMD64.
  Bootstrap and doctor PASS; repository policy and whitespace checks PASS;
  11 infrastructure tests PASS. Ignore tests confirm local .env/config/venv,
  payloads and mobile build state are excluded, while examples/README/locks remain
  eligible. Staged checks and final index state are recorded in the handoff.
- Resolved setup issue: Git ownership validation failed under the sandbox
  identity. Re-running Git bootstrap outside that sandbox succeeded; no global
  trust wildcard or global Git configuration was introduced. Temporary test
  repositories use trust scoped only to their own generated checkout.
- Open issues: no Git commit identity or private remote supplied; no initial
  commit/push. CI on macOS/Linux, local Mac/Xcode/iPhone, GPU/Android checks and
  real artifact storage/download tests are NOT RUN. No stack has been chosen.
- Next action: project owner supplies commit identity and private repository URL;
  publish reviewed bootstrap, then MAC-001 and SURVEY-001. Artifact storage can
  be agreed independently before any dataset acquisition.
- Detailed handoff: `docs/handoffs/INFRA-001-windows-01.md`.
