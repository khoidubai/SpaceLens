# Project context

- Name: **SpaceLens — Low-Cost Mobile-Based 3D Room Reconstruction and Interactive
  Interior Design**.
- Phase: Phase 1 MoGe-2 baseline executed and tested (ADR-0004/0005);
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
runtimes. Infrastructure checks use only standard library; geometry/room tests
use their own pinned CPU dependencies. The owner authorized a local FastAPI and
Three.js research demo; no production storage vendor has been chosen.
Phase 1 uses pretrained MoGe-2 with an isolated Windows PyTorch
runtime, PLY/GLB exports and room.schema.json 1.0.0; the owner names
Unity as the future viewer. See configs/moge2.json for immutable source/weight
references and research/survey/PHASE1_MODELS.md for the scoped comparison.

The owner additionally authorized real MapAnything multi-view inference, isolated
dependencies, case/run management and measured comparisons. Current task branch
is `feat/windows/phase1-multiview`, based on visual-demo checkpoint `cb2da93`.
MoGe baseline source/weights/locks remain preserved. MapAnything Apache V1 is the
smaller official checkpoint selected for the 8 GB feasibility profile; it is not
the latest giant checkpoint. See configs/mapanything.json for exact revisions.
Multi-view execution is pending until checkpoint/dependencies and real GPU
validation succeed. Official paired Desk photographs are available locally;
owner photographs will be provided later. Mobile/Unity deployment stays deferred.

Config precedence: committed base TOML -> committed OS example -> ignored
`configs/local/<profile>.toml` -> supported `SPACELENS_*` environment overrides.
Only infrastructure scripts use the provided config loader. `.env` is a manual
template, not automatically loaded. Future services must implement and document
their own explicit loading behavior.

## Current external state

- Initial infrastructure main commit is `bc55a57`; remote main was fetched.
- Origin: `https://github.com/khoidubai/SpaceLens.git`.
- Task branch: `feat/windows/phase1-moge2`, published and verified at source
  checkpoint `3a3e5fdfb17b0f9c9151d48556d9b07fac952d42`; subsequent result/context
  commits follow on the same branch. Main is unchanged by Phase 1.
- Remote branch rules and CI results have not been inspected.
- Pinned official MoGe-2 ViT-S Normal weights and official sample are local,
  ignored and checksummed; no private capture or dataset was acquired. External
  artifact store/tracker is still unconfigured.
- GPU inference and Windows tests were executed successfully. macOS/Xcode,
  iPhone, Android and cross-hardware repeatability have not been tested.
- Baseline: 390,952 points; full mesh 189,916 triangles / 3,837,344-byte GLB;
  simplified mesh 19,999 triangles / 411,180-byte GLB. Scale is learned and
  uncalibrated. RANSAC found only two wall candidates; room dimensions are null.
- Local ZIP: `artifacts/spacelens-phase1-viewer.zip` (917,711 bytes), containing
  the simplified mesh and metadata, with hashes in the tracked experiment index.
  It has not been uploaded; a private transfer is still required for macOS.

## Boundaries and next milestone

The scoped five-model review is in research/survey/PHASE1_MODELS.md. Broader
`SURVEY-001` must still compare
capture capabilities, reconstruction approaches, mobile/backend options,
compute/memory/latency budgets, privacy, licensing and reproducible evaluation.
The owner accepts later system proposals before implementation beyond the
explicitly authorized Phase 1 scope. Next evidence: overlapping views, orientation
and a measured reference; next integration validation is macOS geometry/import.
Keep room captures private. Any room imagery sharing needs consent and a defined
retention/access policy. Do not invent benchmark results or research conclusions.
