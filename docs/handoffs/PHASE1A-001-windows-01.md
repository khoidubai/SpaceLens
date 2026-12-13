# PHASE1A-001 â€” Manual editable room studio

- Date: 2026-12-13 Asia/Taipei. Status: done. Writer: windows/codex.
- Branch: feat/windows/phase1a-room-editor.
- Base: da8bc5d270f29e4512e7866741dc7403e09c4a30.
- Resume reference: final commit is the pushed branch tip supplied at handoff.
- Remote: origin private SpaceLens; task branch pushed and remote tip verified.
- Working copy: isolated `%USERPROFILE%/.codex/worktrees/phase1a/SpaceLens`.
  Attached to this chat. Original checkout remains on its previous branch with
  the owner's modified presentation untouched; it was never reset/stashed/switched.
- Next writer: macos/codex may fetch and create a new task branch for local
  runtime/viewer checks; Windows retains ownership of the running service only.

## Goal and changes

Owner approved Three.js Phase1A: manual room dimensions, door/window/column
add/edit/delete, interactive visualization and room.json/GLB save. New main
page replaces only the entry point; prior real AI demo is `/reconstruction`,
Lab remains `/lab`, model workers/runtimes/checkpoints/data stay unchanged for1B.

New static room-editor/ index/app/model/scene/strings/styles, explicit Windows
ES-module MIME handling, GLTFExporter added to the existing pinned asset cache/
manifest. Launcher supports --data-root for source worktrees using prior local
runtimes/data; new static cache preferred. New parametric JSON Schema, independent
Node model tests, actual downloaded GLB/JSON verifier, phase docs and memory.
No model or Python dependency changes. Pinned Three.js remains0.180.0/MIT.

The room is rectangular with user-defined interior meters and thickness. Four
wall coordinate/offset conventions are in docs/PHASE1A.md. Real wall openings,
rectangular columns, selection and exact camera resets. Room edits validate
transactionally; invalid imports/resizes/overlaps preserve the applied document.
Local autosave is one browser/origin draft, with transient30-step Undo/Redo.
Optional image previews are local memory; saved hashes/metadata require image
reattachment after reload. No image inference or remote upload in1A.

## Validation

Windows11, Python3.12.10 from the existing .venv-moge2 interpreter, Node native
test runner; Three.js r180, same-origin local modules. Existing geometry stack
used only for file verification. API/TestClient/loopback checks run outside the
Windows sandbox because sandbox socketpair initialization had blocked earlier
tasks. Existing Starlette/httpx deprecation warning remains nonfatal.

Exact commands from this source checkout (substitute the existing interpreter
path for `python` when the worktree has no separate demo environment):

```powershell
python scripts/bootstrap.py
python scripts/doctor.py
python scripts/prepare_visual_demo.py
node --test tests/phase1a-model.test.mjs
node --check services/api/visual_demo/static/room-editor/app.js
node --check services/api/visual_demo/static/room-editor/scene.js
node --check services/api/visual_demo/static/room-editor/strings.js
python -m unittest discover -s tests -v
python scripts/verify_phase1a_exports.py --json artifacts/phase1a/release-exports-02/room.json --glb artifacts/phase1a/release-exports-02/room.glb --report artifacts/phase1a/release-export-validation-02.json
python scripts/check_repo.py
git diff --check
python scripts/check_repo.py --staged
```

45 Python tests and8 Node tests PASS. Doctor, syntax, working/staged guards and
whitespace PASS. Fresh export report filenames are required; reruns must use a
new report path rather than overwrite evidence. Pinned cache8-file integrity
preparation PASS. No observed remote CI/macOS/iOS/Unity result is claimed.

Actual browser checks PASS:

- Blank start; create5Ã—4Ã—3m interior room with0.15m thickness. Add Door/Window/
  Column; edit widths/host walls/positions, delete/undo, select column in3D.
- Reject out-of-bounds column, overlapping openings and invalid room shrink;
  source JSON unchanged. Cancel clears unapplied edits and restores exports.
- Actual mouse orbit/wheel zoom, keyboard pan, camera presets/reset; damping
  cleared so repeated reset returns identical camera values. Cutaway/roof views
  do not affect exported canonical geometry.
- EN/VI switches/persists; reload restores5-component document. Two actual
  official Desk JPEGs selected via native file chooser, validated/hashed/previewed.
  Metadata persists but pixels do not. No private owner capture used.
- Download JSON/GLB, change width6m, reimport previously downloaded JSON and
  restore5m editable room. Invalid legacy-schema JSON rejected with the current
  JSON byte-for-byte unchanged. No JavaScript console errors in final checks.
- Open retained `/reconstruction`: existing saved actual mesh/history/model
  choices load with WebGL ready and no error. No new GPU inference executed.

Final browser exports (ignored artifacts/phase1a/release-exports-02): room.json
2231bytes, SHA256 6e3c2f1c896bb3537dc2896734a42f494a9a40e8ee205607568498195e772d91;
room.glb72172bytes, SHA256 b2fc5ea995464f9c4dbe5b90bb5d53cb77d73e0d66c811edf87cbd05225ceb7e.
Independent verifier PASS: JSON Schema, embedded source/manual provenance,
5elements/2photo references, complete floor/ceiling, exact column dimensions,
actual wall areas minus openings and empty opening centers on all four walls.
GLB37mesh nodes; wall panel counts front4/back4/left3/right3; viewer helpers absent.
These are a deliberately user-defined protocol fixture, not measured real-room
dimensions or reconstruction accuracy. Small report/source hashes are tracked
at research/experiments/phase1a-001/validation.json; binaries remain local.

Initial issues fixed before final checks: nonexistent proposed TextureUtils
module removed after reading actual r180 exporter imports; Windows .mjs served
text/plain fixed to JavaScript; reset damping drift fixed. No failed inference
or fabricated benchmark occurred. Final source browser exports verified again.

## Remaining work and limitations

No blocker for requested1A scope. Rectangular room, rectangular columns, simple
framed openings/panes only. No door-leaf animation, nonrectangular layout,
automatic detection/dimension estimation, furniture, Unity or mobile build.
Column/opening obstruction/accessibility is not evaluated. Browser storage is
not a cross-machine artifact store; downloadJSON and transfer images privately.
The old observed/partial room contract and evidence remain valid separately.

## Resume steps

1. Read root memory and this handoff. Fetch origin/feat/windows/phase1a-room-editor
   and create a fresh task branch; preserve unrelated dirty presentation work.
2. Running Windows URL: http://127.0.0.1:8765/; AI demo /reconstruction, Lab /lab.
   The source worktree server PID is in .cache/visual-demo/server.json; logs in
   artifacts/phase1a/server.*.log. Verify command line before stopping any PID.
3. After reboot, from the source worktree, launch using the original checkout's
   .venv-moge2 Python: `python scripts/serve_visual_demo.py --data-root
   "<original-checkout>" --port8765`. Prepare Three assets in source checkout first.
   Data root is a runtime argument, never committed as a local absolute path.
   Do not launch a second inference server against the same data root. On another
   machine omit --data-root after normal local environment/asset setup.
4. Open main page, create manual dimensions, add/edit/delete elements, inspect
   from several views, saveJSON/GLB, reload/reopenJSON and verify file exports
   with the script above using fresh report paths. JSON is editable source.
5. Next task PHASE1B-001: survey/validate actual reconstruction-to-parametric
   proposals with scale/reference and observed/inferred/user-defined provenance.
   Mobile deployment remains a separately authorized stage; no automatic converter
   or calibrated complete room claim was added by this task.
