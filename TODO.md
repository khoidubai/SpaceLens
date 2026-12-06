# Task board

Statuses: `todo`, `in_progress`, `ready_for_handoff`, `blocked`, `done`.
An owner is `<machine>/<agent>`; an unassigned task is not an exclusive claim.
Publish task claims before simultaneous work. Two agents must not claim the same
task/branch; split independent work into separate IDs.

| ID | Status | Owner | Branch | Acceptance / next step |
| --- | --- | --- | --- | --- |
| INFRA-001 | done | windows/codex | main (bootstrap only) | Scaffold, memory, config tooling and CI created; Windows checks and 11 tests pass. See docs/handoffs/INFRA-001-windows-01.md. |
| REMOTE-001 | blocked | project-owner | main (first publish only) | Supply Git name/email and private GitHub URL/access; make initial commit and push; enable available main protections and required CI checks. See README. |
| MAC-001 | todo | macos/codex | chore/macos/mac-001-bootstrap | Clone pushed repository; bootstrap, run doctor/checks/tests; record macOS/architecture/Xcode versions and results. |
| ARTIFACT-001 | todo | unassigned | chore/shared/artifact-001-store | Agree private storage, access/retention/costs; perform upload/download SHA-256 round trip on both machines. No dataset acquisition yet. |
| SURVEY-001 | todo | unassigned | research/shared/survey-001 | Complete research/survey/README.md checklist, evidence matrix and proposal; obtain explicit owner acceptance; ADR for selected stack. |
| ENV-001 | blocked | unassigned | chore/shared/env-001 | After survey acceptance, generate reviewed component/OS dependency locks and hardware compatibility evidence. |

Core feature work remains blocked by `SURVEY-001`. REMOTE-001 is an external
setup dependency, not evidence that local infrastructure failed. Windows and
macOS may take separate survey subtasks after recording disjoint boundaries.
