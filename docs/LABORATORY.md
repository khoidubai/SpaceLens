# Reconstruction and Benchmark Laboratory

Open http://127.0.0.1:8765/lab on this Windows machine. The original Quick Scan /
Multi-View demo remains at `/`. Both share one GPU scheduling gate and process lock.
This is loopback research software, not a hosted multi-user service.

## Windows setup and launch

Python 3.12.10, NVIDIA driver 621.14 and torch 2.7.1+cu128 were tested on an RTX
4060 Laptop (8,188 MiB). Keep `.venv-moge2` and `.venv-mapanything` intact; follow
[baseline setup](PHASE1.md), [MapAnything setup](MULTIVIEW.md) and
[viewer setup](VISUAL_DEMO.md) first on a new clone. The original preparation
scripts fetch the official sample photographs; no owner room photographs exist yet.

```powershell
.venv-moge2/Scripts/python.exe scripts/setup_lab_runtime.py
.venv-moge2/Scripts/python.exe scripts/prepare_lab_models.py --models moge2 mapanything da3-small da3-base da3-large pi3x
.venv-moge2/Scripts/python.exe scripts/serve_visual_demo.py --port 8765
```

`setup_lab_runtime.py` verifies pinned sparse vendor checkouts and creates missing
`.venv-da3` / `.venv-pi3x` using the committed Windows locks. It checks existing
environments without upgrading them or discarding upstream changes. Download Model
performs this preparation for DA3/Pi3X, then downloads the exact checkpoint with
byte progress and SHA verification. Verify hashes the full local checkpoint.
Status, installation logs, checkpoint verification and actual smoke execution are
separate facts. Test Model executes the official Desk photos; Load keeps a real
resident GPU process; Unload requests cleanup and reports allocator memory after
release. A queued benchmark unloads a resident model before taking the GPU.
Installing other OS environments is not supported by these CUDA locks.

## Model inventory

See [model survey](../research/survey/LAB_MODELS.md) and `configs/models.json` for
immutable source and checkpoint revisions, SHA-256, byte size, licenses, supported
profiles and limitations. Six entries have actual successful inference: MoGe-2,
MapAnything Apache V1, DA3 Small/Base/Large, Pi3X. VGGT-Omega 416 reproduction and
512 remain visibly blocked after an actual HTTP 401 GatedRepo checkpoint request.
LoopVGGT is a disabled optimization, not another model: the official compatibility
guard rejects the available MapAnything V1 fusion layout. No inaccessible weights,
unsupported checkpoint, or synthetic reconstruction is substituted.

Only 1/2 views at long edge 280 have been measured across all six entries here;
the registry's larger input limits are accepted experimental configurations,
not a promise they fit 8 GB. Pi3X is FP16 only in this Windows profile after a real
BF16 attention-kernel failure. DA3 plain S/B/L are arbitrary relative scale.
MoGe/Map/Pi3X produce learned metric estimates without physical calibration.

## Capture and dataset management

Use Dataset Manager to upload JPEG/PNG files, select a browser folder, or import
an existing directory inside repository `data/`. Imports reference images instead
of copying them. Name the dataset and scene; reorder images; explicitly confirm
that multi-view images belong to the same scene; Save creates a revision. The
image identity includes SHA, canonical EXIF dimensions, order and paths. Each
experiment snapshots the manifest and rejects changed input contents. Supported
subsets are the first 1/2/4/8/16/32 ordered images when available. MoGe runs every
selected image independently, explicitly `per_image_unfused`.

Choose a scene or Add scene to edit its name, images and metadata; save before switching scenes. Other scenes are preserved.
Camera information, measurements and references are JSON metadata. Attaching a
file alone does not enable accuracy. See [capture/evaluation guide](DATASET_CAPTURE.md).

## Playground and inspection

Choose dataset, scene, views, exact model/checkpoint, resolution and precision.
Confidence is a per-view quantile, not a calibrated probability shared across
models. MoGe has no confidence map. Configure geometry in model coordinate units;
Generate runs inference, preserves predictions and starts CPU exports/refinement.
Cancel stops only the application's owned worker process tree.

Inspect RGB, depth/confidence previews, original/refined point clouds and GLB,
TSDF GLB, camera frusta and room JSON. Depth PNGs are percentile-normalized
previews; numeric maps remain in NPZ. Orbit/zoom/pan/reset/fullscreen/screenshot
operate on the actual Three.js scene. Individual artifact links export the real
files. Room JSON is partial or unavailable: unknown dimensions stay null, no
hidden walls are filled. TSDF interpolates near observed depth support and is not
a measurement of unseen surfaces. Cross-model cameras stay independent unless
an alignment is verified; this UI permits sync only for the same run/gauge.

## Benchmark and reports

Select one or multiple compatible models, scenes and identical ordered subsets.
Set repeats, warmups, seed, CUDA memory fraction, retention and output directory.
Use explicit configuration JSON to sweep geometry/model settings. Work runs
sequentially, one model per configuration process; repeat runs share loaded weights.
OOM settings are never silently reduced. The error, actual peaks and later valid
configurations are preserved. Retry creates a new experiment with only failed
units/repeats and the original manifest/settings; it may fail again honestly.

Default `artifacts/benchmarks/EXP-<UTC>-<unique>/`; optional subdirectories must
stay inside `artifacts/benchmarks/` or `artifacts/lab-exports/`. No arbitrary local
file moves/deletes. Output contains config, manifest, source snapshot, plans,
hardware, per-unit logs/load/cleanup, per-run raw arrays and exports, CSV, real
OOXML Excel, JSON, Markdown, standalone SVG charts and a ZIP. ZIP is atomically
published before the experiment becomes terminal. No run overwrites another.
Save Selected Results exports actual checked rows/files. Save Experiment refreshes
reports; reopen/save to generate new chart types for older experiments. Open Output
Folder uses the OS file manager. History survives restarts; active work becomes
interrupted with existing results preserved. Delete requires the exact experiment
confirmation and moves its directory into an allowed local recovery folder.

Retention all keeps raw artifacts; models drops NPZ/PNG/PLY but retains GLB and
metadata; metrics drops those plus GLB after diagnostics/export measurements are
saved. Output bytes describe generated run artifacts before retention, including
raw numeric arrays; they are not GLB-only size or ZIP size. Individual file sizes
are in geometry.json (the file-size snapshot precedes writing geometry.json itself). Exporting historical inputs requires separately transferring
the referenced private dataset: experiment ZIPs do not duplicate input photographs.

## Measurement protocol and interpretation

CUDA is synchronized around inference. Timings separate checkpoint verification,
model loading, preprocessing, inference, CPU output transfer, numeric raw export,
geometry and geometry export. Total is their measured pipeline sum; it excludes
HTTP queue wait, worker interpreter/import startup, report generation and ZIP.
Cold means the first prediction in a newly loaded process. Warm means subsequent
predictions; warmups have an explicit flag and are excluded from aggregates.
Statistics separate input identity, configuration, scene, views and cold/warm.
Sample standard deviation is null for one observation. Success/failure rates
include failed measured runs, never warmups. Older runs without export separation
retain unavailable fields; they are not retroactively assigned timing values.

GPU peaks use PyTorch allocated/reserved counters per prediction, including
resident weights. CPU RAM is OS process-lifetime peak RSS/working set, cumulative
across repeats; newer geometry records add the CPU export process peak (maximum
of these sequential processes, not a simultaneous system sum). nvidia-smi samples
board utilization/power/memory around each inference (~1s and endpoint). Sampled
energy integrates only observed intervals, includes desktop/background board
power and excludes CPU energy; short inference sampling is coarse. Monetary cost
stays null without a tariff/protocol. Load/cleanup records distinguish allocator
memory from desktop GPU board usage.

Counts, boundaries/components, plane residuals and predicted-depth consistency
are geometry diagnostics, not accuracy or complete-room coverage. Report charts
label these limitations; no unsupported best-model ranking is highlighted.
Depth RMSE/AbsRel and sampled bidirectional Chamfer/precision/recall/F-score run
only with explicitly verified reference alignment. Layout IoU and dimension errors
remain N/A until a calibrated closed-room representation and protocol exist.

## Actual checks

```powershell
.venv-moge2/Scripts/python.exe -m unittest discover -s tests -v
.venv-moge2/Scripts/python.exe scripts/test_lab_e2e.py --report artifacts/lab/e2e-fresh.json
.venv-moge2/Scripts/python.exe scripts/test_lab_controls.py --report artifacts/lab/controls-fresh.json
```

The first E2E runs six real models, 13 configuration/input units, 13 warmups and
39 measured reconstructions on the official Desk pair. The controls test deliberately
limits the allocator to 20% for a real DA3-Large OOM, verifies continuation/retry,
cancels actual work, measures resident cleanup, runs again and verifies immediate
ZIP readability and metrics-only retention. This does not establish accuracy or
32-view/higher-resolution feasibility. See the experiment report and handoff.
