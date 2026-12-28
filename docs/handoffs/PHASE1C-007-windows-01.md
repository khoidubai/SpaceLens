# PHASE1C-007 — Five-model pilot preparation and execution

- Status:in_progress. Writer:windows/codex.
- Branch:codex/phase1c-five-model-pilot. Base:f6f108617182f08f045fa44f987e2b59ad6cceb6.
- Final source checkpoint supplied by pushed branch tip,not self-referential here.
- Owner explicitly authorizes all five proposed pretrained candidates.

## Changes and protocol

Read research/experiments/PHASE1C_007.md and phase1c-007/source-audit.json.
New preparation/runner/sequential-suite/report scripts. Existing envs/1A/1B/1C
unchanged. Official vendor ObjectClear pinned pristine. Public same-scene Desk,
TV20 and all29object20 masks;no owner private payloads. Pinned checksums and
native archive digests verified before execution. Native GPU backend is explicit;
Vulkan and CUDA are distinct runtime profiles,not identical timing measurements.

## Preparation status

Doctor PASS.68Python tests PASS;new script syntax compiled. Existing isolated
runtime imports all required Torch/XL/Qwen classes with no upgrade. Qwen4B Q4
and Q8 vision projector downloaded and publisher SHA verified. Qwen2B/XL weights
and portable native runtime are downloading. FLUX official config probe returns
401 GatedRepoError;no license agreement accepted or mirror fetched. Access.json
records blocked/not-run;GPU memory and inference time unavailable.

Windows curl HTTPS had connection/revocation errors;standard Python HTTPS keeps
certificate verification enabled. Completed native CUDA download prefixes/parts
retained after stopping slow helper;no claim it is verified or executed. Official
Vulkan archive is much smaller and is a separate declared first native4B trial.

## Resume

Use original data checkout and unchanged .venv-defurnish. scripts/prepare_phase1c007.py
--data-root <data> --models qwen4b qwen2b sdxl objectclear resumes pinned downloads.
scripts/prepare_llama_runtime.py --data-root <data> --backend vulkan verifies
official portable runtime. scripts/run_phase1c007_suite.py --data-root <data>
waits for verified manifests,then sequentially runs Qwen4B Vulkan,Qwen2B,SDXL TV/all,
ObjectClear TV/all. Existing attempt metrics are immutable/resumed,not rerun.
Failed primary TV prevents redundant secondary same-profile run. Any explicit
OOM retry must use a new ID/configuration;do not overwrite failures.

scripts/report_phase1c007.py --data-root <data> verifies actual outputs and writes
portable metrics plus ignored local report.html. All local logs/weights under
.cache,models,artifacts. No cross-machine binary store configured. Remaining:
finish actual GPU runs,record measured successes/failures and quality limits,
update root memory/handoff,run final guards and push final metrics. Do not mark
complete from setup/imports alone. FLUX remains blocked until owner supplies
existing authorized access through normal credential storage,never chat secrets.

Actual first VLM trials:Qwen2B v1 completed6.1113s inference,4331511296bytes
peak allocation;response is a generic remove-furniture instruction. Native4B
first completed generation but failed measurement validation because default
verbosity hid device logs;failed attempt retained. Explicit Vulkan0/projector,
fit off,verbose device logs and ephemeral authenticated loopback rerun confirms
37/37layers GPU offloaded. Raw API/image payloads and ephemeral auth are redacted
from local native log. A separately named empty-room-v2 prompt trial for both
VLMs will test visible material/color descriptions rather than generic removal.
No quality or speed ranking from these individual different-backend runs.
