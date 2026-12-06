# Task board

Statuses: `todo`, `in_progress`, `ready_for_handoff`, `blocked`, `done`.
An owner is `<machine>/<agent>`; an unassigned task is not an exclusive claim.
Publish task claims before simultaneous work. Two agents must not claim the same
task/branch; split independent work into separate IDs.

| ID | Status | Owner | Branch | Acceptance / next step |
| --- | --- | --- | --- | --- |
| INFRA-001 | done | windows/codex | main (bootstrap only) | Scaffold, memory, config tooling and CI created; Windows checks and 11 tests pass. See docs/handoffs/INFRA-001-windows-01.md. |
| REMOTE-001 | in_progress | project-owner | main | Initial main commit and remote are available; verify GitHub main protections and required CI checks. |
| MAC-001 | todo | macos/codex | chore/macos/mac-001-bootstrap | Fetch Phase 1 branch; bootstrap/CPU geometry tests; verify transferred ZIP and Unity importer axes/units; record Mac results before deployment work. |
| ARTIFACT-001 | todo | unassigned | chore/shared/artifact-001-store | Agree private storage/transfer, access/retention/costs; verify viewer ZIP upload/download SHA-256 on both machines. No private dataset acquired. |
| SURVEY-001 | todo | unassigned | research/shared/survey-001 | Complete research/survey/README.md checklist, evidence matrix and proposal; obtain explicit owner acceptance; ADR for selected stack. |
| ENV-001 | blocked | unassigned | chore/shared/env-001 | Broader runtime locks await system survey; scoped Windows MoGe-2 and CPU geometry locks are complete under PHASE1-001. |
| PHASE1-001 | done | windows/codex | feat/windows/phase1-moge2 | Three GPU runs, verified exports/LOD and partial room schema, 27 passing tests, actual measurements, local viewer ZIP and Mac handoff. |
| ROOM-EVIDENCE-001 | todo | project-owner | TBD | Supply overlapping views, orientation evidence and measured reference before claiming complete room dimensions. |
| VISUAL-001 | in_progress | windows/codex | feat/windows/phase1-visual-demo | Integrate real MoGe-2 with local FastAPI/Three.js upload/view/export, test API and browser E2E, keep a Windows localhost service running and record handoff. |
| MULTIVIEW-001 | in_progress | windows/codex | feat/windows/phase1-multiview | Execute official MapAnything on genuine paired indoor views in isolated environment; add cases, comparisons, two web modes and shared evidence. Preserve MoGe baseline. |

Phase 1 MoGe-2 work is explicitly authorized by ADR-0004. Broader architectural
choices remain subject to survey. REMOTE-001 is an external
setup dependency, not evidence that local infrastructure failed. Windows and
macOS may take separate survey subtasks after recording disjoint boundaries.
