# PHASE1C-004 — User background description

- Status:done,implementation;quality improvement unmeasured.
- Owner:windows/codex. Branch:codex/phase1c-background-prompt.
- Base:601e65dc6d78e378f66957c39eb78ed4335be65c.
- Remote:fetch completed;final pushed tip supplied in completion message.

Optional background_prompt (400characters) appended to existing SD positive
prompt after a fixed separator. Blank preserves prior behavior. Negative prompt,
seed,mask,resolution and baseline environment unchanged. Request and effective
prompt saved only in local job/metrics;do not copy owner descriptions into Git.
LaMa text explicitly unsupported and UI disabled;PowerPaint remains held.
No VLM installed,no new architecture selected.1A/1B untouched.

Validation:doctor PASS;Python unittest suite and JS syntax,repo/staged/whitespace
guards run before commit. Actual image quality improvement NOT established.
The change needs matched same-image/mask/seed blank-vs-description trials before
claiming improved accuracy. No new browser/GPU quality benchmark in this task.

Resume:fetch branch,read root memory and docs/PHASE1C.md. Start existing server
from this source with the original data root and .venv-moge2;do not interrupt
active jobs. Refresh1C,select SD-ControlNet,enter a short English description of
visible surrounding colors/materials/light. LaMa cannot consume text. Compare
with blank prompt on identical selection and seed. VLM descriptions must be
editable hypotheses;hidden background cannot be recovered as fact from one image.

Executed results:65Python tests PASS,`node --check services/api/visual_demo/static/phase1c/app.js` PASS,doctor/repo/whitespace guards PASS. Live OpenAPI confirms400character prompt and served HTML contains input. Server restarted only after checking no active1C jobs. No browser interaction or new GPU quality trial claimed.
