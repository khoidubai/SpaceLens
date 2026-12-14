# PHASE1A-002 — Manual furniture catalog and drag/drop editor

- Date/time and timezone:2026-12-14,Asia/Taipei.
- Status:done. Writer:windows/codex.
- Branch:`codex/phase1a-furniture`;base:`3b247123d22f290f69481ecd552a99eadf249a74`.
- Resume reference:final commit supplied by pushed branch tip/completion message.
- Remote:origin fetched;final push verified after commit and reported separately.
- Next writer:unassigned;owner layout feedback before further feature work.

## Goal and changes

Owner explicitly resumes manual1A work after presentation handoff pause:basic
furniture library,drag placement,add/remove and colors.20procedural types added
in furniture.mjs,furniture-scene.js,furniture-ui.js. Existing viewer supports
catalog drop and in-scene pointer drag;OrbitControls disabled only while dragging
an object. Normal camera interaction retained. Inspector supports dimensions,
centerX/Z,baseY,rotation,color,name,apply/cancel/delete. Search,Undo/Redo,autosave,
JSON/GLB all supported. Existing architecture and1B draft separation preserved.

Optional schema `furniture` array;legacy room JSON still valid. Rotated bounds,
elevation,IDs and colors validated atomically;100item cap. Geometry normalized to
declared bounds. GLB includes actual materials/meshes and editable source metadata.
New isolated demo key at `/?demo=furniture`;main manual draft never overwritten.
No external assets/dependencies,AI work or baseline environment changes.

Updated editor app/model/scene/index/styles,JSON schema,existing export verifier,
new Node tests,phase docs and shared memory/ADR-0016. Owner PPTX remains untouched.

## Validation

Windows11,Python3.12.10,existing `.venv-moge2/Scripts/python.exe`;Node native runner.
Commands executed from source worktree:

- `git fetch origin`;`python scripts/doctor.py`:PASS.
- `node --test tests/phase1a-model.test.mjs tests/phase1a-furniture.test.mjs`:
  PASS13tests,including all20types/legacy JSON/rotated bounds/atomic failure.
- `node --check services/api/visual_demo/static/room-editor/app.js` and corresponding
  `scene.js`,`furniture-ui.js`,`furniture-scene.js`:PASS.
- Actual browser at localhost8765:catalog drag adds third object;existing chair
  pointer drag changes X/Z;blue Ldesk rotation90 retained;invalid X=0 rejected;
  all20types inserted/rendered/deleted,Undo/Redo,reload persistence,EN/VI and real
  JSON/GLB downloads:PASS. Console error log empty. No hidden state injection.
- `python scripts/verify_phase1a_exports.py --json <artifacts>/room.json --glb
  <artifacts>/room.glb --report research/experiments/phase1a-002/validation.json`:
  PASS3objects,full shell and GLB furniture metadata/meshes.
- Same command with `all20.json`,`all20.glb`,`all20-validation.json`:PASS;
 20objects,7,500byte JSON,324,688byte GLB. Verifier reloads actual finite meshes.
- `python scripts/check_repo.py`, `python -m unittest discover -s tests -v`,
  `git diff --check`:PASS;60Python tests. `python scripts/check_repo.py --staged`:
  PASS21explicit task files;`git diff --cached --check`:PASS.
- `git diff --exit-code 3b24712 -- ml environments services/api/phase1b
  services/api/visual_demo/static/phase1b`:PASS,unchanged.

Initial shell editing attempt failed on default cp1252 decoding;rerun explicitly
asUTF8 succeeded. First mixed patch failed to match CSS context and was reapplied
without that hunk;no source was discarded. No runtime/test failure remains.

## Artifacts and limits

Ignored data checkout `artifacts/phase1a-furniture/` holds both actual exported
JSON/GLB pairs. Small tracked validation reports contain SHA256/sizes. No artifact
store upload or Mac/iPhone verification. Earlier slide ZIP is a pre-furniture
snapshot;do not label it as evidence of this new feature.

Basic static design assets,not manufacturer/photorealistic models. Folding bed
does not animate;no collision solver,automatic wall attachment or physics.
Overlap permitted intentionally;positions constrained to room. No accuracy claim.

## Resume steps

1. Fetch branch/read AGENTS,memory,this handoff and docs/PHASE1A.md.
2. Existing server remains on8765;refresh main `/` for new tools. For an isolated
   demo use `/?demo=furniture`;prior manual/review drafts remain separate.
3. Drag cards into viewport or click,select to edit,Apply,exportJSON/GLB. Use Top
   view for placement and Y elevation/rotation for AC/art. No GPU/model required.
4. If restarting,use existing environment with `scripts/serve_visual_demo.py
   --data-root <existing-data-checkout> --port 8765`;only one server per data root.
5. Claim a new task for owner feedback;model experiments stay paused unless asked.
