# PHASE1C-006 — Actionable empty-room prompt and automatic filling

- Writer:windows/codex. Branch:codex/phase1c-empty-room-prompt.
- Base:e439235ae20e322c442c4dd8d6443fb3daea5a9c.
- Owner explicitly requests empty-room intent and automatic Desired background
  filling,overriding earlier manual Use requirement. Remove remains separate.
- Final commit/verified remote reference supplied in completion message.

Changes:background_vlm.py builds an explicit fixed intent (empty unfurnished
room,bare walls,clean floor/ceiling,no loose objects) plus filtered VLM context,
capped120characters. This template is authored task conditioning,not a stronger
VLM or new learned observation. Raw answers,observed_context,context_available
and prompt_composition retained in local metrics. If VLM returns no usable
context,only the requested intent template is produced,explicitly recorded.

1C automatically fills editable field on successful suggestion;Use button removed.
Changing selection clears an untouched generated draft;manual edits survive.
Language changes preserve prompt. Custom prompt is prioritized first in SD
conditioning,then same-room perspective suffix;blank preserves historical text.
This avoids burying user intent after a long generic prefix. API contract remains
unchanged and subprocess worker loads new source,so no server restart required.

No weights/dependency/model/mask changes. Select all is required for all detected
objects;only selected mask union changes,missed objects remain.1A/1B untouched.
ADR-0021 documents superseding interaction. No empty-room quality/accuracy claim.

Validation:doctor PASS,68Python tests and JS syntax PASS;repo/staged/whitespace
checks before commit. Browser real sample/results recorded below. Commands:
original .venv-moge2/Scripts/python.exe -m unittest discover -s tests -v;
node --check services/api/visual_demo/static/phase1c/app.js;
python scripts/check_repo.py;git diff --check;python scripts/check_repo.py --staged.

Resume:fetch branch,read root memory,ADR-0021 and docs/PHASE1C.md. Refresh1C.
Detect objects,Select all if desired,Suggest background,and Remove. Edit generated
prompt directly if needed. No retraining or new VLM installation implied. Compare
fixed image/mask/seed before claiming better inpainting quality.

Executed browser:real public Desk upload,29objects Select all,mask20,real VLM
prompt auto-filled with empty-room instruction and wall context. First all-object
trial hallucinated windows on floor;raw output preserved. Conservative opening
filter added;next actual VLM draft retains only orange wall context. No claim
that the filter fixes all hallucinations. Changing selection clears untouched
auto text;manual edits and EN/VI toggle preserve text. No Use button. Actual
SD removal82fdfe576a82484294228f9a9631f4be completed,request prompt leads effective
conditioning.2export validations PASS;outside pixels identical. Browser console
errors empty. Evidence under research/experiments/phase1c-006/. Screenshot local
artifacts/phase1c-empty-room-prompt-ui.jpg. No image-quality improvement claimed.
Final68Python tests,JS/repo/staged/whitespace guards PASS. No new device/env tests.
Branch pushed and exact remote tip verified separately.
