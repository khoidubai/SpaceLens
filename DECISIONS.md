# Decisions

Append ADRs with ID, date, status, context, decision, consequences and revisit
trigger. Supersede explicitly; preserve earlier reasoning. Architectural
decisions require evidence from the technical survey and owner acceptance.

## ADR-0001 — Monorepo and repository memory

- Date: 2026-12-06 (Asia/Taipei)
- Status: accepted for infrastructure, within requested scope.
- Context: two agents on separate operating systems must resume each other's work.
- Decision: one private monorepo, task branches, root shared memory plus unique
  handoff records, relative paths and normalized text. One writer per branch.
- Consequences: shared documents need semantic merge review; task completion
  includes documentation and validation. GitHub settings require remote access.
- Revisit: repository scale or release isolation makes a monorepo impractical.

## ADR-0002 — Keep research choices open

- Date: 2026-12-06 (Asia/Taipei)
- Status: accepted for infrastructure.
- Context: no technical survey has been completed.
- Decision: only Python 3.12 standard-library infrastructure tooling is installed;
  mobile/backend/ML frameworks, model architecture, inference formats, datasets
  and hardware-specific dependencies remain undecided.
- Consequences: no app builds, inference, training, product APIs or performance
  claims in this bootstrap. Runtime environments can use other Python versions
  if future compatibility evidence requires them.
- Revisit: owner accepts `SURVEY-001` and a documented stack proposal.

## ADR-0003 — External immutable binary artifacts

- Date: 2026-12-06 (Asia/Taipei)
- Status: policy accepted; storage provider/tool adoption pending.
- Context: datasets, room captures, checkpoints and run outputs are large/private.
- Decision: Git tracks code/config/small summaries and immutable artifact metadata;
  payloads stay in private external storage with SHA-256 verification.
- Consequences: a code commit alone is insufficient for experiment reproduction;
  artifacts must be uploaded and independently downloaded before handoff. DVC
  and a tracker may be evaluated without assuming either is installed.
- Revisit: ARTIFACT-001 selects a provider and validates two-machine access.
