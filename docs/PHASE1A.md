# Phase 1A — Manual parametric room editor

Owner-authorized scope, 13 December 2026 (Asia/Taipei). The main page `/` and
alias `/room-editor` are the new Three.js room editor. The existing real AI
demo is at `/reconstruction`; `/lab`, existing APIs, runtimes, checkpoints,
predictions and experiments remain available for Phase1B. No new inference
architecture, model, CUDA environment or mobile framework is installed.

## Setup and launch

Use the existing visual-demo environment (FastAPI/Uvicorn/Pillow) and Python3.12.
No model weights or GPU are needed to edit a manual room. From a normal checkout:

```powershell
python scripts/bootstrap.py
python scripts/prepare_visual_demo.py
.\.venv-moge2\Scripts\python.exe scripts/serve_visual_demo.py --port 8765
```

For a fresh machine, follow docs/VISUAL_DEMO.md to install the pinned demo
environment first. Three.js remains0.180.0/MIT. Asset preparation verifies npm
tarball SHA512 and caches eight explicit files, including GLTFExporter; the
runtime uses only local same-origin assets. Do not reuse the older seven-file
cache without preparing the additional exporter module. No bundler/npm install
or CDN is needed at runtime. `.mjs` MIME is explicitly JavaScript on Windows.

An isolated worktree can reuse a prior checkout's data/runtimes:

```powershell
# Run from the new source checkout with an existing environment interpreter.
python scripts/serve_visual_demo.py --data-root "<existing-checkout>" --port 8765
```

Static code and prepared Three assets come from the source checkout; model
workers, local data and retained artifacts use the explicit data root. No files
or weights are copied between environments. Do not run two inference services
against the same data root concurrently: their in-memory queues and recovery
operations are not a distributed scheduling system. The launcher stays bound
to127.0.0.1. PID/logs are recorded locally by the launching agent, not committed.

## Use

Furniture extension (PHASE1A-002,14December2026): the Objects & furniture library
contains20original procedural models:desk,Ldesk,gaming desk,dining/coffee tables,
office/gaming/dining chairs,stool,sofa,armchair,bookshelf,wardrobe,cabinet,
single/double/folding beds,standing fan,air conditioner and wall art.
Click to insert at center or drag a card into the3D view. Drag an existing object
to move along X/Z;Top view helps. Click/list-select to edit name,width/height/depth,
centerX/Z,baseY elevation,Y rotation in degrees and primary color,then Apply.
Delete,Cancel,Undo/Redo and autosave work with furniture. Furniture must fit the
rotated room bounds;invalid edits/resizes preserve the applied state.

Up to100furniture items are allowed separately from architecture. Overlap is
permitted for manual layouts. AC/art placement is manual using elevation and
rotation;there is no automatic wall attachment. Models are basic static shapes,
including the folding-bed type;no folding animation,physics or photorealism.
Furniture persists in optional `furniture` JSON and canonical GLB metadata/meshes;
old documents without this array still open. These are user-designed assets.
`/?demo=furniture` provides an independent demo draft without changing main1A
or1B review drafts. Refresh the page to load the new tools;no inference required.

1. Enter room name, **interior width, length, height** and wall thickness in
   meters, then Create3D room. Initial dimensions are blank; the app never
   pretends an example value was measured from an image.
2. Add Door/Window/Column. Choose a wall and distance along it for openings,
   plus width/height and window sill height. Columns use width/depth/height
   and X/Z position measured at the column's front-left floor corner. Apply
   commits the edit; typed but unapplied values are excluded from exports.
3. Select an element in the list or click visible geometry. Edit fields and
   Apply, or Delete. Undo/Redo retain up to30 edits during the session. Cancel
   discards an unapplied element edit; the dimension form also has Cancel.
4. Drag to orbit, scroll/pinch to zoom, right-drag or focused-canvas arrow keys
   to pan. Perspective/Top/Front/Right presets and Reset refit the camera.
   Cutaway hides camera-facing walls for inspection. Ceiling is optional in
   the viewer; canonical exports always include it and all four walls.
5. Optional JPEG/PNG reference photos stay in browser memory. Up to12 distinct
   images,20MiB each/50MP, validated by image decode and SHA256. They are for
   visual reference only: no inference, automatic extraction, remote upload
   or fake reconstruction is performed. Save/create the room before attaching.
6. Save room.json to retain/edit/transfer the source document. OpenJSON validates
   and restores it. Autosave stores one active room in this browser/origin;
   history and photo pixels are not persisted. Clearing browser storage loses
   the draft. JSON contains photo metadata/hashes, so reattach images to preview
   after reload or on another computer. DownloadJSON is the portable save.
7. ExportGLB downloads the actual generated shell/elements with embedded manual
   metadata. Grid/axes/selection helpers, lights and cutaway visibility are
   excluded. JSON is the editable source; GLB is the derived viewing asset.
   EN/VI preference is shared with the original demo and survives reload.

## Geometry and document contract

Contract: packages/contracts/parametric-room.schema.json; schema_version
`spacelens.parametric-room/1.0`. This is deliberately separate from the existing
experimental observed/partial `room.schema.json`. Legacy reconstruction JSON
must not be silently imported as a complete manual room.

Origin: **interior front-left floor corner**. Right-handed,+Y up,+X right,+Z
toward the back. Frontwall Z=0, backwall Z=length, leftwall X=0, rightwall X=width.
For front/back walls, opening offset increases along+X from the left. For
left/right walls, it increases along+Z from the front; this convention does
not reverse when the camera moves. All distances are meters. Thickness extends
outward, floor belowY=0 and ceiling aboveY=height. Frames may extend slightly
beyond wall thickness; full GLB bounds therefore exceed the interior dimensions.

Every room and element explicitly records user-defined provenance. Rectangular
shape and thickness are user declarations, not observed or calibrated facts.
Doors are framed openings without animated leaves; windows have a simple frame
and transparent pane. Columns have rectangular cross sections. Wall panels are
partitioned around opening rectangles, merged where possible, with physical
thickness/reveals/corner fills; no painted-on opening or fragile CSG dependency.

Validation: room width/length0.5–50m, height0.5–10m, thickness0.05–0.5m;
up to100 elements; component dimensions at least0.1m. Components must fit the
room/wall. Openings on the same wall cannot overlap; columns cannot overlap
other columns. Touching boundaries are allowed, with1e-8m numerical tolerance.
Invalid edits/resizes/imports leave the applied room intact. Column/opening
accessibility or physical obstruction relationships are not assessed in1A.
JSON imports are capped at1MiB and image references are metadata only.

## Verification

```powershell
python scripts/doctor.py
node --test tests/phase1a-model.test.mjs
node --check services/api/visual_demo/static/room-editor/app.js
node --check services/api/visual_demo/static/room-editor/scene.js
.\.venv-moge2\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-moge2\Scripts\python.exe scripts/verify_phase1a_exports.py --json <downloaded-room.json> --glb <downloaded-room.glb> --report artifacts/phase1a/new-report.json
python scripts/check_repo.py
git diff --check
```

Node tests require Node18+ for native test runner/structuredClone. The export
verifier uses existing geometry dependencies, checks JSON Schema, GLB source
metadata, floor/ceiling/column geometry, actual wall area minus openings on all
four walls, and exclusion of viewer helpers. Use a fresh report path. Browser
testing remains necessary for real rendering/selection/import/download/persistence.
See PHASE1A-001 handoff and research/experiments/phase1a-001/validation.json for
executed results. No photo-derived accuracy, mobile or macOS runtime is claimed.

## Next phase

PHASE1B-001 now implements a separate [image-proposal page](PHASE1B.md) at
`/phase1b`. Manual1A remains available. Reviewed copies open with a review query
and independent draft key; original manual drafts are never replaced. Optional
source audit metadata persists in JSON/GLB and records later dimension overrides.

Phase1B can propose structure/dimensions from the preserved reconstruction
adapters, then ask for user correction. It must retain observed, inferred and
user-defined provenance separately, require reference evidence for metric
accuracy, and explicitly convert into this parametric contract. Unity/mobile,
automatic segmentation and nonrectangular floorplans remain deferred. Manual
furniture is now implemented by PHASE1A-002;automatic furniture detection is not.
