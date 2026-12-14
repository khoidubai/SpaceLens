# Phase 1B — Photo-derived empty-room reconstruction

## Actual pilot status — 14 December 2026

Latest: [MVInpainter-F256 pilot](../research/experiments/PHASE1B_004.md) has
actually run2/4/8view profiles in a separate native environment. No OOM;
peak allocated3.9259–5.2610GiB. Official selective shoe removal is promising;
full-furniture Desk results and consistency improvements are mixed. Edited first
view is fixed. Real comparison images/metrics and appearance-only GLBs are saved.
Prototype improvements are useful evidence while complete-room acceptance stays
open.1A/app/old1B remain unchanged. Next: cleaner anchors/masks and overlapping
captures; see PHASE1B-004 handoff. No new inference button is added by this trial.

Previous core pilot:
The owner-approved core pretrained stack has now run in an isolated native
Windows runtime. Memory feasibility passed on RTX4060 8GB; empty-room quality
failed. **Conditional1B integration is held**, so the page below remains the old
proposal helper. No1A/app/static behavior changed. See
[measured report](../research/experiments/PHASE1B_003.md) for actual times,VRAM,
exports,quality failures and exact resume steps. Corrected1B is not complete.

## Corrected target — 14 December 2026, Asia/Taipei

The owner corrected the scope: photograph a furnished room, potentially from
four corners, reconstruct it in3D, then remove its contents to produce an empty
architectural room. **This target is not implemented.** The proposal/review
helper documented below is useful infrastructure, not completion of1B.

Required flow:

1. Capture overlapping genuine views; reconstruct the furnished scene with
   existing adapters. Preserve raw predictions, poses and scale provenance.
2. Separate architecture (walls, floor, ceiling, doors/windows and structural
   columns) from movable furniture. Built-in/ambiguous objects need review.
3. Keep masks consistent across views and remove corresponding3D geometry.
   Removing pixels in one photograph is not a cleared3D room.
4. Recover background from other views when actually observed. Deleting a sofa
   can expose a hole in the wall/floor; unseen regions require explicit inferred
   structural completion or user input, never fabricated measured dimensions.
5. Fit an editable architectural representation to evidence; allow correction
   in1A. Preserve raw/cleared comparison and observed/inferred/user provenance.
   Export roomJSON and GLB; retain the independent manual1A tab/draft.

Subsequent owner clarification: target automatic completed/textured empty3D output;
the earlier simple-material-only endpoint is superseded (ADR-0013). Appearance,
shadow handling and consistency across views require additional modules.
Four photos do not guarantee coverage, overlap, scale accuracy or8GB feasibility.
Single-view hidden structure is especially underconstrained.

Acceptance requires a real furnished scene, actual furniture removal in3D,
architecture retained and coherent during orbit, unresolved/inferred surfaces
visible for review, and editable exports. Raw inference, successful UI tests or
a user-dimensioned rectangular shell alone are insufficient. No quality/runtime
measurements establish complete-room correctness yet; partial execution metrics
are available in the linked pilot reports.

Next is acceptance and execution of a surveyed implementation plan for semantic
separation,3D removal and structural completion. No additional architecture is
selected for implementation by this analysis.
The completed [pretrained survey](../research/survey/PHASE1B_PRETRAINED.md)
proposes components and fixed feasibility pilots; none has been installed or
executed by the survey, and full8GB support is not established.
Official [MapAnything](https://github.com/facebookresearch/map-anything) provides
geometry reconstruction; view-consistent object removal/completion is a distinct
research problem illustrated by [SPIn-NeRF](https://spinnerf3d.github.io/).
These references do not establish compatibility, licensing approval or performance
of a future integration on this machine. See ADR-0012.

## Existing proposal/review helper — historical implementation

Owner-authorized implementation, 13 December2026 Asia/Taipei. This is a separate
page/tab at **http://127.0.0.1:8765/phase1b**. Manual1A remains at `/` and
`/room-editor`. The original raw demo is `/reconstruction`, advanced Lab `/lab`.
No page, manual draft, pretrained adapter, checkpoint or environment is replaced.

## Run and compare

Use the existing source checkout/environment/asset setup in PHASE1A.md. From
the current worktree, the existing .venv-moge2 interpreter launches:

```powershell
python scripts/serve_visual_demo.py --data-root "<original-checkout>" --port 8765
```

Omit --data-root for a normal clone with its own prepared runtimes/data. Exactly
one inference service may own a given data root. The launcher is loopback only;
phone photographs must be available for upload on this computer. This is not
a native phone capture deployment. No new model/dependency installation occurs.

Open1A and1B in separate browser tabs/windows for the professor to compare.
Navigation between phases opens another tab. Keep the manual1A room open;
newly reviewed1B rooms open as separate editor copies with independent drafts.

## Workflow

1. Choose an existing image case or upload1–4 genuine JPEG/PNG photographs,
  20MiB each. One image uses the original MoGe-2 profile. Two–four images use
   original MapAnything ApacheV1 and require the same-room assertion. Duplicate
   file content is rejected as an additional viewpoint. Camera-upright is an
   optional **unverified assumption**, not IMU/gravity evidence.
2. Analyze & propose runs the actual existing GPU worker. The durable job,
   RGB/depth/point-cloud/full+LOD GLB, original partial room and measured timings
   are produced by the retained pipeline. Progress is actual worker stage and
   elapsed waiting time. A browser reload can resume its active job ID.
3. Inspect actual RGB/depth views and interactive mesh/point cloud. Toggle the
   inferred plane outlines; select a plane in the list to highlight its outline.
   Geometry is model-predicted visible support, not sensor ground truth. A convex
   outline can cross holes/occlusions, so no filled plane is synthesized.
4. Review candidate planes: their geometric category, sampled support and median
   fitting residual are evidence, not calibrated semantic confidence. Assign
   left/right/front/back/floor/ceiling, ignore, or leave unassigned. Roles are
   user decisions. Furniture or duplicate plane fragments may be present.
5. Width, length, height and thickness start **unknown/blank**. Enter measurements
   manually. After explicit assignment of opposing boundaries, an optional
   near-parallel-plane separation may be offered; it stays unverified and needs
   explicit acceptance of model scale. Relative-scale models never supply meters.
6. Confirm the rectangular shell and all dimensions, including unobserved
   boundaries. Save review, then open the reviewed room in a new1A editor tab.
   No complete room is created while any required dimension is unknown. The
   rectangular shell is user-approved completion, not observed reconstruction.
7. In the reviewed editor copy, adjust dimensions and add/edit/delete doors,
   windows and columns using1A controls. SaveJSON/GLB normally. Original plane
   evidence and reviewed decisions remain in `reconstruction_proposal`; later
   dimension edits are recorded separately as user overrides. Source raw
   reconstruction is not changed. Raw-to-parametric spatial alignment remains
   **not established**, rather than silently rotating/scaling source geometry.

The original pipelines do not automatically identify doors/windows/columns.
Those outputs are empty/unsupported, never silently assumed absent in the real
room. Full room extent and metric accuracy require additional views/orientation/
reference measurements. Single view cannot establish occluded room boundaries.

## Evidence and contracts

The method reuses `ml/reconstruction/room.py` outputs already generated by
workers: bounded RANSAC planes, support envelopes, unverified categories and
source-coordinate metadata. No new semantic detector or architecture is selected.

`room-proposal.schema.json` (`spacelens.room-proposal/1.0`) describes immutable
evidence. Dimensions/thickness remain null and accuracy/semantic verification
false. Original CV equations are retained; outline vertices convert to glTF
with diag(1,-1,-1), matching existing GLB axes. `raw_room_sha256` hashes parsed
evidence serialized by Python `json.dumps(sort_keys=True)` with default ASCII/
separators; it is a canonical object-content digest, not the original file bytes.

Pair suggestions require unique user-assigned roles, normalized normals with
absolute dot>=0.99, and offset separation within editor limits (0.5–50m for
width/length,0.5–10m height). Near-parallel separation is approximate; these gates
do not prove true room boundaries. Small duplicate fragments are not promoted
to dimensions. Original evidence dimensions never become the bounding-box size.

The reviewed document uses the existing1A parametric contract. Its final room
parameters are user-defined post-review. An additional audit object records
source/proposal/review IDs, manual versus accepted-estimate decisions, original
planes/assignments, unobserved-boundary completion and unverified accuracy.
GLB embeds this audit. Original manual-only documents remain compatible.

## Local persistence and API

- `POST /api/phase1b/jobs`: validated image IDs delegate to the unchanged legacy
  generate function/profile. No direct paths or replacement predictions accepted.
- `POST /api/phase1b/proposals` with run_id: completed actual outputs only.
- `GET /api/phase1b/proposals` and `/{id}`: saved evidence/history.
- `POST /api/phase1b/proposals/{id}/suggestions`: assigned-boundary candidates.
- `POST /api/phase1b/proposals/{id}/reviews`: complete explicit user review;
  returns a new immutable review and `/room-editor?review=<id>` URL.
- `GET /api/phase1b/reviews/{id}`: reviewed editor document/source audit.

Server records live under ignored artifacts/phase1b/proposals and reviews in
the explicit data root. Original images/jobs stay in their existing locations.
Draft review inputs use `spacelens.phase1b.draft.<proposal-id>`. Reviewed editor
copies use `spacelens.phase1b.editor.<review-id>`; the manual key
`spacelens.phase1a.room.v1` is never used by transfer. A separate page showing
1A does not receive replacement messages. Server reviews and downloadedJSON
retain the original review even after local editor overrides. Clearing browser
storage loses local drafts, not durable server reviews. Photo pixels require
reattachment in1A; metadata/hash identity transfers without embedding images.

Download proposalJSON includes the original evidence plus user_review_draft and
optional_separations; unknown values remain null. It is a review dossier, not
a complete room JSON. Download reviewed roomJSON/GLB after completing review.

## Verification

```powershell
python scripts/doctor.py
python -m unittest discover -s tests -v
node --test tests/phase1a-model.test.mjs
node --check services/api/visual_demo/static/phase1b/app.js
node --check services/api/visual_demo/static/phase1b/viewer.js
python scripts/test_phase1b_e2e.py --input-root "<data-checkout>" --report artifacts/phase1b/new-e2e.json
python scripts/verify_phase1a_exports.py --json <downloaded-room.json> --glb <downloaded-room.glb> --report artifacts/phase1b/new-export-check.json
python scripts/check_repo.py
git diff --check
```

Use the existing GPU interpreter, official Desk inputs and a fresh report path.
The E2E actually uploads bytes, runs both models sequentially, checks RGB/depth/
PLY/GLB, null dimensions, missing-review rejection, source immutability, contracts
and durable reviewed copies. Browser tests verify upload, actual generation,
history/reload, raw/outline display, manual completion, new-tab transfer, editing/
export and persistence. A newly opened manual1A page must retain its prior JSON.
No simulated predictions, fabricated accuracy, Mac/mobile result or controlled
model-quality ranking is claimed. See the PHASE1B-001 handoff and validation.json.
