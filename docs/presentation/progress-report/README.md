# SpaceLens research progress presentation

Prepared for Prof. Prasan Kumar Sahoo, Chang Gung University.
Student: NGUYEN TRAN NGUYEN KHOI. Date: 7 December 2026.

Deliverables: SpaceLens_Progress_Report.pptx, SpaceLens_Progress_Report.pdf,
Speaker_Notes.md, screenshots/ and figures/. Fifteen slides including an appendix
chart. All authored slide text/notes and the included screenshot crops are English.
Original uncropped interface captures retain the application's existing localization.

PowerPoint COM opens an untitled read-only instance of ABC Lab_Template.potx,
duplicates its supplied body slide and fills the actual master/layout. The original
POTX remains unchanged. validation.json records its SHA, inherited slide size,
master/layout inventory, original media preservation, notes and overflow checks.
All15 slides were exported by Microsoft PowerPoint and individually reviewed.
The local rendered/ folder contains the PNG review copies.

Measured values come from research/experiments/lab-001/clean-source-pilot.json,
experiment EXP-20261206-165719-2f1ffc46, source2be8323 dirtyfalse. Tables use means
over3 warm repeats after1 warmup, same official Desk pair/long edge280. Map/DA3
use BF16, Pi3X FP16. GPU values use maximum allocated peaks. Outputs include
arrays/maps/geometry before retention. These are compute/feasibility measurements,
not ground-truth accuracy or a quality ranking. Geometry/scale thresholds differ
physically across relative and learned-scale families. No reliable room dimensions,
real capture generalization, mobile deployment or gated-model success is claimed.

Screenshots show the actual running local web application. Raw/refined/TSDF/point
cloud views were selected from saved DA3-Base two-view outputs in Three.js.
Original RGB/depth/confidence PNGs come from unit-0008/run-001 in that experiment.
Screenshot crops retain the complete geometry and remove excess dark margins.
No AI-generated reconstruction or illustration is included. A captured setup form
on slide6 and a separate saved DA3-Base output demonstrate different UI states.

build.ps1 reproduces the deck using installed Microsoft PowerPoint and local
assets. deck-content.json holds editable copy/tables/notes. Run from the project
root: powershell -NoProfile -File docs/presentation/progress-report/build.ps1.
The chart PNG/SVG is a scientific plot of recorded results; tables and pipeline
shapes remain editable in PowerPoint. Reconstruction implementation is unchanged.
