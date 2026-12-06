# Project context

- Name: **SpaceLens — Mobile-Based 3D Room Reconstruction and Interactive
  Interior Design**.
- Phase: owner-authorized Phase 1 MoGe-2 baseline implementation (ADR-0004);
  broader mobile/system survey remains pending.
- Goal: research a mobile capture, 3D reconstruction and interactive interior
  design workflow, with reproducible evaluation and a usable mobile client.
- Windows responsibilities: GPU computing, training, computer vision,
  reconstruction, AI backend, Android Emulator.
- macOS responsibilities: Unity viewer/mobile development, Xcode/iOS builds, deployment and
  testing on iPhone 16 Pro Max. Hardware/API capabilities must be verified.
- Collaboration: two Codex agents, independent local clones, one private GitHub
  repository. No dependency on either machine's conversation history.
- Shared truth: these root memory files, handoff records, ADRs, Git history and
  versioned artifact manifests. Remote work is shared only after a successful push.

## Current infrastructure contract

Monorepo with isolated mobile/API/ML/research areas. Python 3.12 is only the
standard-library infrastructure baseline, not a commitment for future ML
runtimes. CPU checks need no third-party dependencies. No application or ML
framework, storage vendor or product API schema has been chosen. Phase 1 now
uses pretrained MoGe-2 with an isolated Windows PyTorch runtime; the owner names
Unity as the future viewer. See configs/moge2.json for immutable source/weight
references and research/survey/PHASE1_MODELS.md for the scoped comparison.

Config precedence: committed base TOML -> committed OS example -> ignored
`configs/local/<profile>.toml` -> supported `SPACELENS_*` environment overrides.
Only infrastructure scripts use the provided config loader. `.env` is a manual
template, not automatically loaded. Future services must implement and document
their own explicit loading behavior.

## Current external state

- Initial infrastructure main commit is `bc55a57`; remote main was fetched.
- Origin: `https://github.com/khoidubai/SpaceLens.git`.
- Task branch: `feat/windows/phase1-moge2`; initial clean state preserved.
- Remote branch rules and CI have not been activated or observed.
- Pinned official MoGe-2 ViT-S Normal weights and official sample are local,
  ignored and checksummed; no private capture or dataset was acquired. External
  artifact store/tracker is still unconfigured.
- macOS/Xcode, iPhone, GPU and Android checks have not been run.

## Boundaries and next milestone

The next research milestone is `SURVEY-001` in `TODO.md`. Survey must compare
capture capabilities, reconstruction approaches, mobile/backend options,
compute/memory/latency budgets, privacy, licensing and reproducible evaluation.
The owner accepts the resulting proposal before implementation begins.
Keep room captures private. Any room imagery sharing needs consent and a defined
retention/access policy. Do not invent benchmark results or research conclusions.
