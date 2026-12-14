# PHASE1B-004 — MVInpainter actual multi-view removal pilot

14 December2026, Asia/Taipei. **F256 memory feasibility PASS on RTX4060 Laptop8GB.**
Selective removal is promising on the author's room sample; improvements on the
previous difficult Desk pair are mixed. This is useful prototype evidence, not
completion of automatic empty-room reconstruction. Manual1A, the app, existing
1B page, baseline environments and running service remain unchanged.

## Execution and provenance

Official [MVInpainter source](https://github.com/ewrfcas/MVInpainter) pinned at
`323d7f6ce3f73b0f263eb7f07dc48aefa6f27f34`; official
[released weights](https://huggingface.co/ewrfcas/MVInpainter) pinned at
`76efe783a68be715bff5a680d40d9defb4d696e6`. F256 archive4,464,945,535 bytes,
SHA256 `1213340cbfa9d3e36701b48dc55717ddc1f9cb2795bd7e9af94c92e861120073`.
Official RAFT checkpoint63,286,168 bytes, SHA256
`aa69222a8ebecef5a588ad01fa83391617e5bdb63c8d75bb2779e93ea9f6dec8`.
Full archive, extracted files and RAFT were verified; no random/missing tensors.
Full MV state restores UNet, learned prompt, LoRA and motion/flow parameters
with `<All keys matched successfully>`. All safety flags were false.

New isolated `.venv-mvinpainter`, Windows11/Python3.12.10,
Torch2.7.1+cu128/Diffusers0.29.2/Transformers4.37.0/PEFT0.8.2/MMFlow0.5.2/MMCV1.7.2.
Exact successful freeze and setup: `environments/windows/mvinpainter/`.
Only verified SD VAE/tokenizer/safety/config files are reused read-only from
the prior model cache; no baseline environment dependency changes. Inference
is offline and sequential under the existing shared GPU lease. No training.

This is an inference compatibility port, **not an unmodified official CLI**:

- Pristine pinned MV source is retained. A runtime copy adds `.clone()` to two
  overlapping learned-token shifts required by PyTorch2.7; intended copy semantics
  stay intact. Per-file before/after hashes are in each run.
- Isolated MMFlow copy restricts eager registries to RAFT and removes unused
  compiled Correlation registration. Actual pretrained RAFT, its pure-PyTorch
  correlation lookup and the author's tensor-returning decoder still run. Flow
  arrays are exported and validated finite; no substitute/fake flow is used.
- Absent/null scheduler keys in the released YAML inherit pinned SD defaults;
  resolved values are recorded. Training/CLIPViT-H/LPIPS evaluation dependencies
  are omitted; this pilot does not claim their published metrics.

The source is Apache2.0; the inspected MV weight card has no explicit license
field. SD and RAFT/MMFlow have separate license conditions. See the prior
[component audit](../survey/PHASE1B_PRETRAINED.md). Research testing does not
establish permission to redistribute weights or ship a commercial product.

## Inputs and fixed profiles

All profiles:256x256, FP16,50 DDIM steps, guidance1.0, seed42. Aspect-preserving
letterbox retains the full photograph; padding is never a removal mask. Final
target images preserve every original pixel outside the supplied mask.

- **Desk forward/reverse:** exact same two genuine MapAnything views and furniture
  masks as PHASE1B-003. First view is the prior generated edited image, held fixed;
  reversing order uses the other prior generated image as anchor. These anchors
  already contain furniture artifacts. Same images/masks/reference are used for
  an additional real SD1.5+ControlNet baseline at256/50steps without texture warp.
- **Official room4/8:** genuine author-provided room sequence, sorted indices
  `[0,6,12,18]` and `[0,3,6,9,12,15,18,21]`. Official masks target the **shoes**,
  not every piece of furniture. Author-provided edited first-view reference is
  uniformly resized512->256 with explicit metadata and held fixed. It is not
  ground truth.8views is within the documented F256 training range8–24;
 2/4view runs are outside that range and are exploratory.

No private owner captures, synthetic viewpoints, duplicate views or empty-room
ground truth. Official sample provenance is the pinned repository's
`demo/removal/room/`. No new room dimensions are inferred by this experiment.

## Measured performance

Single functional runs, not repeated latency benchmarks. GiB=2^30 bytes.

| MV run | Views | RAFT(s) | MV inference(s) | Worker total(s) | Peak allocated(GiB) | Peak reserved(GiB) | Sampled whole-board(GiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| desk-forward-003 |2 |3.935 |16.785 |59.607 |3.9259 |4.1641 |4.5938 |
| desk-reverse-001 |2 |2.881 |15.752 |54.781 |3.9259 |4.1641 |4.9385 |
| official-room4-001 |4 |3.075 |15.601 |56.037 |4.3716 |4.8418 |5.6201 |
| official-room8-001 |8 |1.581 |12.541 |31.715 |5.2610 |6.1699 |7.0781 |

Worker totals include imports, file verification, model loading, real optical
flow, MV inference and image export. They exclude prior reconstruction,
segmentation/reference generation, subsequent comparisons and GLB export.
Inference uses synchronized CUDA timing via the existing stage recorder.
Board measurements sample the whole GPU every0.5s plus query overhead and include
desktop/background allocations; allocated/reserved use PyTorch peak counters.
No OOM in these4 successful profiles; this does not establish higher-resolution,
more-view, concurrent-use or arbitrary-photo8GB support.8view was faster in this
single observation; caching/clock/load differences preclude scaling conclusions.

Matched SD256 inference: forward14.213s,reverse5.518s; peak allocated3.1267GiB.
Both use one target plus the same fixed reference. MV jointly processes the
sequence and adds RAFT; do not equate these stage times with complete pipeline
latency or rank speed from these unrepeated observations.

## Removal and consistency observations

**Positive selective-removal result:** the official4/8view contact sheets show
the shoes removed across the selected target viewpoints, with generally coherent
rug/floor continuation. Small soft patches and mask-boundary texture differences
remain. Furniture outside these masks intentionally remains. This demonstrates
selective multi-view removal with a good edited reference; it does not demonstrate
emptying all room furniture or improvement over a matched official-room baseline
(none was executed on this scene).

**Desk remains difficult:** large furniture-shaped regions, new colored panels,
chair/table-like forms, blur and stretched textures remain in both orderings.
Reverse MV avoids some of the matched SD baseline's extreme blue/turquoise
appearance, but still creates object-like structures. Forward has no convincing
removal improvement. The prior edited anchor itself is visibly wrong, limiting
what reference-conditioned generation can propagate. No reliable overall winner
for full defurnishing can be claimed from this pair.

Measured pose-based color-discrepancy proxy on the exact same visible masked
support pixels; lower indicates lower color discrepancy, **not accuracy**:

| Ordering | Support pixels | Matched SD256, no warp | MV256, no warp | Prior SD512 + explicit reprojection |
| --- | ---: | ---: | ---: | ---: |
| Forward |30,004 |55.390 |62.013 |1.141 |
| Reverse |15,359 |62.360 |44.857 |6.757 |

Values are mean absolute RGB error on0–255. Forward worsens; reverse improves
against the matched no-warp baseline. Different support sets prevent comparing
forward/reverse as a single score. Estimated uncalibrated poses/depth, occlusions,
lighting and blur confound this proxy. The prior512 result directly copied
reprojected colors and therefore has artificially favorable discrepancy; its
very low score does not establish better removal. No calibrated geometry,
coverage, perceptual accuracy or empty-room ground-truth score is reported.

## Artifacts and exports

Ignored local payload prefix: `artifacts/phase1b/mvinpainter-pilots/`.
Each successful run stores actual input/mask/reference, raw generated images,
original-resolution composites, real flow, progress and exact stage metrics.
Official runs additionally have `contact-sheet.png`; Desk runs have
`comparison.png`, `comparison.json`, `empty.glb`, `empty.ply`.

Desk forward GLB4,214,236 bytes;reverse4,221,656 bytes. Each has159,906 triangles,
of which67,370 remain explicitly inferred from the previous geometry prototype,
and342,897 points. **Only appearance changes here:** existing partial completed
geometry/poses are reused. MVInpainter is not a geometry reconstruction model;
these exports do not prove a coherent newly reconstructed empty room.
Official samples have no calibrated poses/depth in this pilot, so no3D export
or numeric pose-based consistency score is fabricated for them.

[Portable validation manifest](phase1b-004/validation.json) contains exact metrics,
compatibility hashes, source/lock hashes and payload sizes/SHA256. Four run checks
pass, including input immutability, distinct views, finite flow, strict restored
weights, target pixel preservation, matched references and actual GLB reload/count.
Binary payloads remain local; artifact-store transfer for macOS is unconfigured.

## Preserved failures

1. Initial dependency build: missing `pkg_resources`; fixed only in the new env
   by pinned setuptools/wheel and `--no-build-isolation`.
2. Original eager MMFlow import: missing `mmcv._ext` for unused model families;
   isolated RAFT-only import adaptation described above, no fabricated op.
3. `desk-forward-001`: actual RAFT and strict model loading, then
   `KeyError: beta_schedule`; recorded failed run. Explicit pinned scheduler
   fallback for absent/null released fields resolved the config mismatch.
4. `desk-forward-002`: PyTorch overlapping token assignment error before completing
   the first diffusion iteration; recorded failed run. Hashed RHS-clone adaptation
   resolved it, with successful execution in fresh `desk-forward-003`.

No profile/view count/resolution silently changed after a failure. Failed run
metrics are included in the portable manifest. Neither failure was CUDA OOM.

## Reproduce and next step

From the source checkout, `$dataRoot` points to the existing ignored data checkout.
Follow `environments/windows/mvinpainter/README.md` first. Use **fresh** output IDs
instead of overwriting the immutable measured runs.

```powershell
$mvPython = "$dataRoot/.venv-mvinpainter/Scripts/python.exe"
$oldPython = "$dataRoot/.venv-defurnish/Scripts/python.exe"
& $mvPython scripts/run_mvinpainter.py --data-root $dataRoot --case desk --output "$dataRoot/artifacts/phase1b/mvinpainter-pilots/NEW-desk"
# Reverse: same command with --reverse and a separate output ID.
& $mvPython scripts/run_mvinpainter.py --data-root $dataRoot --case official-room --config configs/mvinpainter-room8.json --output "$dataRoot/artifacts/phase1b/mvinpainter-pilots/NEW-room8"
# Four-view: use configs/mvinpainter-room4.json and its own output ID.
& $oldPython scripts/mvinpainter_matched_baseline.py --data-root $dataRoot --mv-run "$dataRoot/artifacts/phase1b/mvinpainter-pilots/NEW-desk" --output "$dataRoot/artifacts/phase1b/mvinpainter-pilots/NEW-sd"
& $oldPython scripts/compare_mvinpainter.py --data-root $dataRoot --mv-run "$dataRoot/artifacts/phase1b/mvinpainter-pilots/NEW-desk" --baseline "$dataRoot/artifacts/phase1b/mvinpainter-pilots/NEW-sd"
# Frozen validation command intentionally targets the named original experiment IDs.
& $oldPython scripts/validate_mvinpainter_pilot.py --data-root $dataRoot
```

Next quality work: a small reviewable object with reliable masks and a cleaner
fixed reference on overlapping room captures; then expand target furniture area
and validate corresponding3D removal/architecture. Report prototype improvements
separately from the final empty-room acceptance gate. No training, higher model
or app replacement was introduced. See ADR-0015 and the handoff for exact checks.
