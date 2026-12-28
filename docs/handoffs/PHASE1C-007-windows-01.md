# PHASE1C-007 — Five-model pilot preparation and execution

- Status:ready_for_handoff;FLUX inference criterion blocked on official account access. Writer:windows/codex.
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

## Historical preparation checkpoint (superseded by final results below)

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

## Historical preparation resume (do not repeat completed runs)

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

## Final outcome and ownership

Preparation checkpoint above is historical. All four accessible model bundles
and official Vulkan runtime now publisher-SHA verified.15actual attempts,
12completed/3retained failures;FLUX access probe401,not run. Owner review and
normal authorized FLUX access are the next actions. No new UI integration or
default change. Next writer may take ownership only after fetching this task
branch and confirming no other writer;macOS cannot validate RTX compatibility.
No binary transfer configured;weights,public images/raw outputs/logs remain
local ignored payloads. Source/metrics/manifests are portable.

Read research/experiments/PHASE1C_007.md final section and validation.json for
every run's actual settings/time/memory/file size/SHA. SDXL all five profiles
fit8GB but generate furniture-like contents;ObjectClear succeeds with explicit
offload compatibility adaptation,removes many objects but still generates
chairs/artifacts. Neither reliable empty-room quality. Qwen2B/4B yield richer
architectural descriptions but no downstream quality gain measured;4B door
claim unverified. Memory scopes/backends/tokens differ,not a speed ranking.

Retained failures:native4B GPU-log validation001,ObjectClear CPU/CUDA001/002.
ObjectClear compat-v3 copies pinned licensed pipeline locally and changes one
device-selection line to execution-device;VAE stays CUDA-resident. Vendor/weights
unchanged. Successful TV512/all512 and official short512(BICUBIC688x512) saved.
15run metrics include real raw results and exact outside-mask preservation.

Changed areas:five new research scripts,phase1c-007 audit/access/native runtime/
validation summaries,this protocol/handoff and root shared-memory/authorization.
Git diff against base confirms no services/ml/configs/environments/apps/packages
changes. Existing owner presentation drafts and application left alone.

## Final validation commands and limits

Run from this source checkout;`$data` denotes the original local data checkout,
not the isolated source worktree. Exact relative command forms executed:

```powershell
& "$data/.venv-defurnish/Scripts/python.exe" scripts/doctor.py
& "$data/.venv-defurnish/Scripts/python.exe" -m py_compile scripts/prepare_phase1c007.py scripts/prepare_llama_runtime.py scripts/run_phase1c007.py scripts/run_phase1c007_suite.py scripts/report_phase1c007.py
& "$data/.venv-moge2/Scripts/python.exe" -m unittest discover -s tests -v
& "$data/.venv-defurnish/Scripts/python.exe" scripts/report_phase1c007.py --data-root $data
& "$data/.venv-defurnish/Scripts/python.exe" scripts/check_repo.py
git diff --check
```

Doctor PASS during task;compile PASS. Full demo-env regression68/68 PASS,none
skipped. An inference-env check also returned OK but skipped37web checks due
missing web dependencies;not used as full regression evidence. Existing
FastAPI/Starlette httpx deprecation warning retained;no upgrade performed.
Report PASS:15actual attempts,all12completed outputs verified. Repo guard
PASS324files;final staged guard PASS9files and cached whitespace check PASS.
No new browser E2E because existing application was not changed.
No FLUX GPU trial and no ground-truth accuracy. GPU jobs sequential/lease-held.

## Exact resume steps

1. Fetch/check out codex/phase1c-five-model-pilot only in a clean owned tree;
   read AGENTS/context/progress/TODO/decisions and this report. Final pushed tip
   is supplied in delivery message. Source244d96f and9d8f22d plus per-run script
   hashes identify historical development snapshots,not clean benchmark claims.
2. On Windows open `$data/artifacts/phase1c007/report.html` for actual comparison.
   Inspect raw native and strict composition separately. Portable validation.json
   contains15run summaries;large payloads must be fetched/transferred explicitly.
3. Completed GPU trials need no repeat. For reproducibility use fresh output
   directories only. Common profiles use `--resolution 512 --steps 20`;SDXL
   alternatives add `--resolution 1024 --inpaint-task surfaces-v2 --strength 1.0`.
   ObjectClear official resize uses explicit `--resize-profile objectclear-short512`.
   VLMv2 uses `--vlm-task empty-room-v2`;4B adds `--native-backend vulkan`.
   Runner requires `--data-root $data --model <name> --case tv|all --output <fresh>`.
   Legacy sequential suite preserves initial failed primary attempts and skips
   their dependent secondary;manual follow-up IDs in validation.json are final.
4. FLUX:owner obtains normal official account access locally;never paste tokens.
   Repeat the pinned access probe first,then plan/record a distinct explicit
   memory profile before downloading/executing. Do not bypass gate via mirrors.
5. Owner reviews whether to authorize broader real scenes/paired VLM-inpainting
   quality tests or UI promotion. Current evidence supports research use only.
   Keep1A/1B/current1C working and defaults intact while assessing candidates.

Remote origin/task branch exists;initial244d96f checkpoint pushed and verified.
Final code+memory+metrics are committed together and pushed after staged checks;
actual final SHA and remote equality are reported in delivery,not inside their
own commit. Binary upload remains NOT configured and macOS GPU validation NOT run.
