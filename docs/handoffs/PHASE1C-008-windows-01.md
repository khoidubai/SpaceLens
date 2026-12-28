# PHASE1C-008 — Usable tested models in1C

- Status:done. Writer:windows/codex.
- Branch:codex/phase1c-model-selectors. Base:7fe5d80abeddfb91ccf0da4023fef1e1133734df.
- Execution chronology:actual UTC job timestamps in phase1c-008/validation.json.
- Final commit/ref and verified push are supplied by delivery message.
- Next writer:owner use/feedback first;fetch branch and transfer write ownership
  explicitly before another agent edits these same1C files.

## Goal and changes

Owner objects to report-only delivery after trials. Enable real use of tested
ObjectClear,SDXL,Qwen2B/4B in the existing1C UI;preserve1A/1B and baselines.
configs/removal_models.json now exposes XL capabilities/status,including disabled
FLUX with official401reason. configs/background_models.json defines separate
VLM choices;Qwen2B UI default,legacy SmolVLM API default preserved. Old SD removal
default unchanged. Existing PowerPaint held state unchanged.

New ml/defurnishing/advanced_models.py extracts verified007 inference profiles,
removes frozen input/hardcoded orange-wall assumptions and accepts current image/
mask/text. SDXL1024long/20steps/CFG8/.99;ObjectClear official short512/ceil16,
20steps/CFG2.5/AGF/compat-v3 execution-device+resident VAE. Vendor and weights
unchanged. VLM2B BF16/SDPA/full512/greedy128;4B Q4/Q8 verified Windows Vulkan,
explicit GPU offload check,temporary authenticated local server terminated.
Reuses unchanged .venv-defurnish;no packages or new weights installed.

Router/worker validate model capabilities/local availability,share GPU lock and
lease,and retain raw native outputs and strict selected-mask composites. Native
memory counter is null for Torch allocation;sampled whole-board displayed
separately. Qwen raw response/provenance retained locally;editable draft combines
explicit empty-room intent and bounded actual description. Sentence-boundary
truncation preferred inside legacy400character limit. First two VLM jobs used
word-only clipping;retained,not overwritten. Final4B job verifies corrected draft.

Frontend adds two selectors,capability-aware prompt controls,automatic fill,
notes,measurements and cache-versioned assets. ObjectClear fixed task does not
accept arbitrary background text;UI disables text/suggestion for that choice.
SD/SDXL accept text. VLMs still require completed segmentation/selection,although
Qwen sees full image and ignores mask. No automatic removal after suggestion.
New raw artifact name explicitly allowlisted;logs/compatibility source stay local.

Touched:1C configs/API/worker/static,new adapter/validation script,API tests,
docs/PHASE1C.md,ADR-0022 and shared memory. Diff against base confirms no changes
to reconstruction/1A/1B source,both model configs or environment declarations.
Original checkout's owner presentation edits remain untouched.

## Actual validation and artifacts

Windows11,Python3.12.10,RTX4060 Laptop8GB. API server uses original .venv-moge2;
inference uses existing .venv-defurnish. Data root is original local checkout;
source/static comes from isolated task worktree. Only one8765server retained.
Read research/experiments/phase1c-008/validation.json for six real jobs and hashes.
All use official public Desk input hash e383b9b2...;no private captures in report.

| Actual browser job | ID | Worker(s) | Result |
| --- | --- | ---: | --- |
| DINO/SAM detection |e9c29b1344184c089d1dadd3652c16ab |17.4942 |29accepted proposals,not verified object truth |
| Qwen2B |cc1f62ddbda84b5587caa5796625a813 |33.0219 |Prompt auto-filled,4.0626GiB Torch peak |
| Qwen4B first |3e7af998278c40bcbf863ad8250c4d73 |14.9247 |Prompt auto-filled,native GPU confirmed |
| SDXL with Qwen4 draft |8b80794168cb4fd4bdc864d24eedfc76 |46.8967 |1024x768,27.8876s inference,5.3131GiB allocated |
| ObjectClear |82834d3a20294f97843037133d54fd5b |45.7353 |688x512,20.7821s inference,5.7022GiB allocated |
| Qwen4 final sentence-bound draft |33c182f2702c428089567f9054dbdb61 |14.5953 |1.2632s request,4.3174GiB sampled whole-board |

These are individual different-scope observations,not ranking or quality gain.
ObjectClear still generates chairs/artifacts;SDXL still regenerates contents.
Qwen4 mentions an unverified door. No hidden-background truth or accuracy.

Actual browser:public image upload -> Detect -> Select all29 -> grow20 ->
Qwen2/4 suggestion and auto-fill -> SDXL Remove -> result download -> ObjectClear
Remove -> result+mask downloads. ObjectClear text/suggest disabled;VLM manual
edit retained after selection clear/reselect. EN/VI toggle PASS,console errors
empty. Live ObjectClear result left visible;1C tab retained. No raw image upload
to an external service. Downloads exist locally;payloads are not committed.

Exact commands executed from source checkout (`$data` is original data root):

```powershell
& "$data/.venv-moge2/Scripts/python.exe" scripts/doctor.py
& "$data/.venv-defurnish/Scripts/python.exe" -m py_compile ml/defurnishing/advanced_models.py services/api/visual_demo/object_removal.py services/api/visual_demo/object_worker.py
node --check services/api/visual_demo/static/phase1c/app.js
& "$data/.venv-moge2/Scripts/python.exe" -m unittest discover -s tests -v
& "$data/.venv-defurnish/Scripts/python.exe" scripts/validate_phase1c008.py --data-root $data --extra-job 33c182f2702c428089567f9054dbdb61
git diff --check
```

Doctor infrastructure PASS;compile/JS syntax PASS;70/70tests PASS,none skipped.
Existing FastAPI/Starlette httpx deprecation warning,unchanged dependencies.
Artifact audit PASS6jobs,matching input/selected+dilated masks/raw sizes/exact
outside-mask pixels/SDXL effective prompt/nativeGPU counters. Repository/staged
guard PASS329files;staged guard PASS18files and whitespace PASS. No macOSGPU validation.

## Remaining limitations and exact resume

FLUX is not installed,not executable;HTTP401 requires normal authorized account
access. No gate acceptance or mirror bypass. PowerPaint remains old held option.
Experimental labels do not mean quality solved. New UI enables owner comparison.
No artifact store configured;weights/raw data not pushed. All shared files are
code and small sanitized measurements/manifests.1A/1B and baseline envs preserved.

1. Fetch task branch into a clean owned checkout;read AGENTS/root memory and this
   handoff. Windows runtimes/models must exist under the selected data root.
2. Existing server is ready at http://127.0.0.1:8765/phase1c. Refresh to get current
   versioned frontend. Upload,detect,select masks,choose remover/VLM,then suggest
   and/or remove. Select all is still necessary for all detected objects.
3. Restart only when idle,one server per data root:
   `& "$data/.venv-moge2/Scripts/python.exe" scripts/serve_visual_demo.py --data-root $data --port 8765`.
   Working directory must be this task source checkout. Native8877server is
   temporary and should not remain after a VLM job.
4. Source/metrics are portable. Reuse official pinned preparation scripts for
   missing payloads or explicitly transfer checksummed public artifacts. Do not
   copy entire environments or private captures into Git.
5. Next acceptance:owner image/model feedback,then targeted quality changes.
   Do not withhold these callable experimental options awaiting another survey.
