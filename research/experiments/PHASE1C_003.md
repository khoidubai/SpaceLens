# PHASE1C-003 — Actual matched LaMa and PowerPaint v2.1 pilots

2026-12-14,Asia/Taipei. Owner authorized execution after the PHASE1C-002 survey.
Windows11,Python3.12.10,NVIDIA GeForce RTX4060 Laptop8GB. Six successful real
sequential GPU runs plus one preserved failed LaMa loading attempt. No training,
mock data,synthetic room photo or ground-truth accuracy.1A/1B and old runtime
dependencies remain unchanged.

## Cases and fair-comparison limits

`owner-current20`:latest actual owner1C removal job at session start,
`aedbd004d51649c9844c1f442ad3206f`,parent `11a64c5b07994f3d804f29850ab2fb5d`,
all34selected IDs and its actual exported20px dilation mask.1280x720 working,
512x288 inference. Private photo/mask/results remain local. The assistant did
not visually inspect this private case;owner review is still required.

`desk-tv20`:existing official Desk sample,segmentation
`5546ee60814b4a829b8aad107b6ac960`,TV ID1. Union mask expanded with41x41 square
kernel (radius20),1280x960 working,512x384 inference. Same public photograph
provenance as PHASE1C-001 and MULTIVIEW-001;no duplicated fake multi-view input.

Both cases frozen under `artifacts/phase1c-removal-pilots/cases/`. Within each
case **identical PNG image and binary mask SHA256s across all three methods**;
see [validation.json](phase1c-003/validation.json).20px is at working resolution,
approximately8px at model scale. No crop,extra dilation or feathering added.
New adapter raw predictions are retained before upscaling/composition.
All original outside-mask pixels are exactly preserved in exported results.

SD reference is a new explicit35step/seed73/guidance9/ControlNet0.6 run using
the unchanged helper and weights,not a copy of an old output. Its named profile
uses the declared generic room/negative text rather than historical per-selected
label text. LaMa is single-pass FP32;PowerPaint uses its official learned removal
task tokens,35steps/seed73/guidance7.5/BrushNet1/UniPC,FP16 and CPU offload.
Thus source/mask are matched,but native prompts/architecture are not identical.

## Actual measurements

GiB=2^30bytes. Inference is the synchronized adapter stage timer. Worker includes
Python imports,queue,checkpoint hashing/loading,inference,composition and PNG
writes;excludes frozen-case preparation. Cold-process imports and OS caches vary;
these are single observations,not repeated latency averages or a speed ranking.

| Case/model | Inference(s) | Worker(s) | Peak allocated(GiB) | Result PNG(bytes) |
| --- | ---: | ---: | ---: | ---: |
| Owner / SD-ControlNet |6.2854 |64.3803 |3.1262 |784401 |
| Owner / LaMa |0.3397 |6.0570 |0.3203 |697169 |
| Owner / PowerPaint v2.1 |19.8689 |39.3958 |4.4038 |792811 |
| Desk TV / SD-ControlNet |7.6040 |45.2286 |3.1553 |1460252 |
| Desk TV / LaMa |0.5801 |14.6984 |0.3628 |1459769 |
| Desk TV / PowerPaint v2.1 |21.6066 |52.2155 |4.4505 |1449196 |

No OOM or silent fallback. Peak allocated and reserved are actual per-process
PyTorch counters. Full JSON also includes nvidia-smi whole-board usage sampled
every0.5s plus query overhead and worker RSS. Whole-board includes desktop/other
processes and can miss brief spikes;it is not the allocation column above.
Do not extrapolate this512profile to full phone resolution or other hardware.

## Observed public-case quality and integration

- SD reference:TV remains/transforms into object-like content.
- LaMa:TV removed,but nearby poster/map texture extends incorrectly down the
  wall. Unselected support/cables remain outside the removal mask. This is a
  useful experimental option,not faithful recovery of an unseen clean wall.
- PowerPaint:replaces the masked TV area with chair/picture-like contents.
  Fits memory but no demonstrated removal-quality gain on this hard case.

No numerical quality/accuracy metric without clean reference. Neither method
solves automatic empty-room3D reconstruction. Owner case is pending owner visual
assessment. Contact sheets exist locally for both cases;private sheet is never
embedded into prompts or tracked docs.

`configs/removal_models.json`:SD remains default,LaMa enabled and labeled
experimental,PowerPaint present but disabled with quality-review note.1C gets
`GET /api/phase1c/models` and optional POST removal `model`;omission preserves
legacy SD behavior. Each new model dispatches its own interpreter,verified
manifest and pinned pristine source. Shared GPU lease serializes all inference.
No1A/1B source/config/environment changes;both live pages returned200 and matched
their unchanged source bytes. UI detects an old server without registry and
omits the new field until model-endpoint support is confirmed.

## Source,weights and compatibility

- [Official LaMa](https://github.com/advimman/lama/tree/786f5936b27fb3dacd2b1ad799e4de968ea697e7),
  pinned pristine source,Apache2. Original author-linked big-lama ZIP,
  381428720bytes;Drive IDs and computed SHA256 in validation manifest. No inspected
  publisher checksum;ZIP CRC plus extracted-file SHA256 verified.
- [Official PowerPaint](https://github.com/open-mmlab/PowerPaint/tree/5b4c3d52291709fcec2a1870d987da693fd3549c),
  pinned pristine source,MIT;
  [v2-1 weight revision](https://huggingface.co/JunhaoZhuang/PowerPaint-v2-1/tree/5ae2be3ac38b162df209b7ad5de036d339081e33),
  weight card Apache2,underlying SD/RealisticVision conditions remain separate.
  Full approximately9.52GB bundle;all LFS SHA256s match publisher,small files are
  locally hashed at pinned revision. No redistribution of payload in Git.

LaMa initially failed restricted Torch loading of original legacy training
metadata (`desk-tv20-lama-001`). Failure and initial compatibility-copy hash are
retained. Final adapter uses pristine official FFC generator,real Lightning
dependency and explicit known metadata type allowlist under `weights_only=True`.
Every generator key strictly matches;training/discriminator-only exclusions
counted. No dummy class,random-weight substitution or unrestricted pickle load.

PowerPaint Python3.12 runtime uses Transformers4.37 instead of upstream4.28
because old tokenizers lacks the normal wheel path. Official TokenizerWrapper
and all three learned10-vector task embeddings are preserved. Legacy position
buffer is exactly checked and retained persistent;strict learned text/BrushNet
and empty base-UNet diagnostics verified. Explicit CPU-offload sequence includes
both text encoders,BrushNet,UNet,VAE;no later pipe.to(cuda). Existing SD safety
checker/feature extractor remains enabled and returned false for both cases.
Initial MMEngine transitive NumPy incompatibility corrected only in new env.
Both final environments passed pip check. Setup/locks:
[LaMa](../../environments/windows/lama/README.md),
[PowerPaint](../../environments/windows/powerpaint/README.md).

## Reproduce and validate

Run from the source checkout,using absolute `$dataRoot` for the existing local
data checkout. Keep GPU runs sequential;use a fresh output folder each attempt.

```powershell
& "$dataRoot/.venv-lama/Scripts/python.exe" scripts/run_removal_pilot.py --data-root $dataRoot --case desk-tv20 --model lama --output "$dataRoot/artifacts/phase1c-removal-pilots/desk-tv20-lama-NEW"
& "$dataRoot/.venv-powerpaint/Scripts/python.exe" scripts/run_removal_pilot.py --data-root $dataRoot --case desk-tv20 --model powerpaint --output "$dataRoot/artifacts/phase1c-removal-pilots/desk-tv20-powerpaint-NEW"
& "$dataRoot/.venv-defurnish/Scripts/python.exe" scripts/run_removal_pilot.py --data-root $dataRoot --case desk-tv20 --model reference --output "$dataRoot/artifacts/phase1c-removal-pilots/desk-tv20-reference-NEW"
& "$dataRoot/.venv-moge2/Scripts/python.exe" scripts/verify_removal_pilots.py --data-root $dataRoot --report research/experiments/phase1c-003/validation.json
```

Verifier audits the six original named runs;new run names stay separate unless
the protocol/report is explicitly extended. Frozen-case preparation script is
specific to this machine's recorded source jobs and refuses overwrites;do not
expect those private payloads on macOS without an authorized private transfer.

Browser actual public upload →29instance masks →TV selected →LaMa/grow20
→completed result →both downloads. Removal `668fe279b0cf44c8959736d7da38a343`,
segmentation `e1ebd19420c94d69858cb5b76cc481a6`. LaMa UI inference0.6806s,
worker23.3360s,peak0.3628GiB. Both downloaded files match artifact SHA256s;
model selection survives EN/VI toggle;console errors empty.
[Two actual browser artifact validations](phase1c-003/browser-validation.json)
verify binary masks,exact selected/dilated union and unchanged outside pixels.
Screenshot `artifacts/phase1c-removal-pilots/phase1c-lama-ui.jpg`,public sample.
64Python/13Node tests PASS;repo/staged guards and whitespace checks recorded
in the handoff. Public/private contact sheets and PNGs stay outside Git.

Next:owner evaluates results/masks. Broader real cases and controlled context/mask
experiments may follow explicit task scope. PowerPaint stays held;no automatic
promotion into1B or new architecture/training implied.
