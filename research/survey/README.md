# SURVEY-001 — Technical survey gate

Scoped Phase1B deliverable: [pretrained automatic room defurnishing survey](PHASE1B_PRETRAINED.md)
(2026-12-14), with pinned source/weight metadata and an8GB feasibility/integration
proposal. This scoped survey does not complete the broader system survey below.

Deliver a sourced comparison matrix and a recommendation with alternatives,
limitations, licenses and access dates. Separate published claims from measured
results; mark untested claims. No model architecture or product feature is
implemented before owner acceptance.

Acceptance checklist:

- Define capture assumptions: RGB/depth/IMU, sensor access, iOS/Android capability
  differences, offline vs backend operation, privacy and room-scale constraints.
- Compare suitable reconstruction families and existing work: inputs/outputs,
  geometric fidelity, failure modes, training/inference resources, licenses and
  reproducibility. Do not pick a family only from a demo.
- Compare mobile frameworks/native bridges and backend options against capture,
  rendering, interaction, deployment and platform maintenance requirements.
- Define measurable accuracy/completeness/scale, latency, memory and usability
  criteria, dataset/split strategy and Windows/iPhone evaluation protocol.
- Compare environment compatibility, hardware budgets, integration risks,
  artifact storage and dependency costs.
- Propose a minimal validated baseline, milestones and explicit decision points;
  attach sources and any measured environment evidence.
- Record owner acceptance in DECISIONS.md before opening core implementation
  tasks. Pending/unknown values stay visible.
