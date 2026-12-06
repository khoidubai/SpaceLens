# Project context

- Name: **SpaceLens — Mobile-Based 3D Room Reconstruction and Interactive
  Interior Design**.
- Phase: infrastructure bootstrap; technical survey is pending.
- Goal: research a mobile capture, 3D reconstruction and interactive interior
  design workflow, with reproducible evaluation and a usable mobile client.
- Windows responsibilities: GPU computing, training, computer vision,
  reconstruction, AI backend, Android Emulator.
- macOS responsibilities: mobile development, Xcode/iOS builds, deployment and
  testing on iPhone 16 Pro Max. Hardware/API capabilities must be verified.
- Collaboration: two Codex agents, independent local clones, one private GitHub
  repository. No dependency on either machine's conversation history.
- Shared truth: these root memory files, handoff records, ADRs, Git history and
  versioned artifact manifests. Remote work is shared only after a successful push.

## Current infrastructure contract

Monorepo with isolated mobile/API/ML/research areas. Python 3.12 is only the
standard-library infrastructure baseline, not a commitment for future ML
runtimes. CPU checks need no third-party dependencies. No application or ML
framework, architecture, pretrained model, dataset, storage vendor, API schema,
or mobile framework has been chosen.

Config precedence: committed base TOML -> committed OS example -> ignored
`configs/local/<profile>.toml` -> supported `SPACELENS_*` environment overrides.
Only infrastructure scripts use the provided config loader. `.env` is a manual
template, not automatically loaded. Future services must implement and document
their own explicit loading behavior.

## Current external state

- Local Git initialized on `main`; initial commit/push is pending.
- Local commit name/email are not configured; no author identity was invented.
- GitHub owner/repository URL and account access have not been supplied.
- Remote branch rules and CI have not been activated or observed.
- No datasets, weights, external artifact store or tracker have been provisioned.
- macOS/Xcode, iPhone, GPU and Android checks have not been run.

## Boundaries and next milestone

The next research milestone is `SURVEY-001` in `TODO.md`. Survey must compare
capture capabilities, reconstruction approaches, mobile/backend options,
compute/memory/latency budgets, privacy, licensing and reproducible evaluation.
The owner accepts the resulting proposal before implementation begins.
Keep room captures private. Any room imagery sharing needs consent and a defined
retention/access policy. Do not invent benchmark results or research conclusions.
