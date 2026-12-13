# Shared contracts

Reserved for reviewed API schemas, coordinate conventions, units, scene formats
and model input/output contracts. `room.schema.json` 1.0.0 now describes the
Phase 1 experimental partial-room output; it forbids a complete-room validity
claim. The adapter Python contract is in ml/reconstruction/contracts.py. Changes
will require versioning, compatibility evidence and both machine owners' review.
Small synthetic test fixtures may be committed after privacy/license review.

Phase1A adds `parametric-room.schema.json` (`spacelens.parametric-room/1.0`),
a separate user-defined rectangular editor document with dimensions, manual
openings/columns and reference-image metadata. See docs/PHASE1A.md for interior
origin, wall offsets, units and containment/overlap validation. This document
does not supersede the observed partial-room contract or assert AI accuracy.

Phase1B adds `room-proposal.schema.json` for immutable model-predicted plane
evidence with null unknown dimensions and explicit unverified semantics/scale.
Review is separate: the existing parametric room document gains optional
`reconstruction_proposal` audit metadata and later editor overrides. Manual1A
documents stay compatible. See docs/PHASE1B.md for role/scale gates and transfer.
