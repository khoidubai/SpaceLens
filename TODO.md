# Task board

Statuses: `todo`, `in_progress`, `ready_for_handoff`, `blocked`, `done`.
An owner is `<machine>/<agent>`; an unassigned task is not an exclusive claim.
Publish task claims before simultaneous work. Two agents must not claim the same
task/branch; split independent work into separate IDs.

| ID | Status | Owner | Branch | Acceptance / next step |
| --- | --- | --- | --- | --- |
| INFRA-001 | done | windows/codex | main (bootstrap only) | Scaffold, memory, config tooling and CI created; Windows checks and 11 tests pass. See docs/handoffs/INFRA-001-windows-01.md. |
| REMOTE-001 | in_progress | project-owner | main | Initial main commit and remote are available; verify GitHub main protections and required CI checks. |
| MAC-001 | todo | macos/codex | chore/macos/mac-001-bootstrap | Clone pushed repository; bootstrap, run doctor/checks/tests; record macOS/architecture/Xcode versions and results. |
| ARTIFACT-001 | todo | unassigned | chore/shared/artifact-001-store | Agree private storage, access/retention/costs; perform upload/download SHA-256 round trip on both machines. No dataset acquisition yet. |
| SURVEY-001 | todo | unassigned | research/shared/survey-001 | Complete research/survey/README.md checklist, evidence matrix and proposal; obtain explicit owner acceptance; ADR for selected stack. |
| ENV-001 | blocked | unassigned | chore/shared/env-001 | After survey acceptance, generate reviewed component/OS dependency locks and hardware compatibility evidence. |
| PHASE1-001 | in_progress | windows/codex | feat/windows/phase1-moge2 | Owner-authorized official model survey; execute pinned pretrained MoGe-2; export/test observed geometry and partial room metadata; record actual evidence and macOS integration instructions. |
| ROOM-EVIDENCE-001 | todo | project-owner | TBD | Supply overlapping views, orientation evidence and measured reference before claiming complete room dimensions. |

Phase 1 MoGe-2 work is explicitly authorized by ADR-0004. Broader architectural
choices remain subject to survey. REMOTE-001 is an external
setup dependency, not evidence that local infrastructure failed. Windows and
macOS may take separate survey subtasks after recording disjoint boundaries.
