# SpaceLens — Slide authoring handoff

Snapshot:14 December2026,Asia/Taipei. Research implementation;development and
model experiments paused at the owner's request. Prepare **10–12 slides in
English**, concise and visual. This document is the factual input for another AI,
not a request to run more models or implement features.

Student: **NGUYEN TRAN NGUYEN KHOI**. Project: **SpaceLens — Low-Cost Mobile-Based
3D Room Reconstruction and Interactive Interior Design**. Retain the supplied
ABC Laboratory design if making PowerPoint. Original template is in the owner's
Downloads folder, named `ABC Lab_Template.potx`;never modify that original.
Existing December7 PPTX/PDF are historical,not the current results snapshot.

## Message to the slide-writing AI

Create an honest research-progress presentation from the12-slide outline below.
Use2–4short bullets per slide and large actual screenshots. Clearly distinguish
implemented features,experimental prototypes and future work. Include successes
and visible failure examples. Use only supplied actual measurements. Never
invent accuracy,room dimensions,user-study results,complete-room success rates
or mobile deployment. Public model-demo images are test samples,not owner captures.
Do not present the shoe-removal sample as removal of all room furniture.

## Suggested12-slide deck

| Slide | Title | Content to communicate | Visual |
| --- | --- | --- | --- |
|1 | SpaceLens: Research Progress | Student name;Phase1 reconstruction and editable-room prototypes;14December2026 | One real reconstruction preview |
|2 | Goal and Current Scope | Phone RGB photos -> reconstructed room -> empty architectural room -> editable design.1A is implemented;complete automatic1B remains research work. | Simple flow with implemented/experimental/planned labels |
|3 | Implemented Local Research Platform | Python FastAPI,Three.js viewer,real upload/inference,depth/point cloud/mesh,orbit/zoom/pan/reset,full/simplified mesh,exports and recorded metrics. | `playground-ui.png` or raw viewer screenshot |
|4 | Phase1A: Editable Parametric Room | User-entered width/length/height;manual door/window/column add/edit/delete;camera presets,undo/redo,JSON save/load and GLB export;independent manual draft retained. | Current1A screenshot if available;otherwise capture using instructions below |
|5 | Single-Image and Multi-View Baselines | Real pretrained MoGe-2 and MapAnything ApacheV1;separate environments;genuine overlapping views. Use the matched Desk measurements below. | Actual RGB/depth and points or mesh |
|6 | Reproducible Experiment Workflow | Multiple cases/run history,model registry,benchmark tooling,raw/refined/TSDF experiments;immutable manifests,isolated dependencies and shared Git memory. | `benchmark-ui.png` plus `history-ui.png` |
|7 | Phase1B: From Furnished to Empty Rooms | Raw reconstruction +semantic masks +object removal +inferred background. Existing1B page is a proposal/review helper,not a completed automatic empty-room generator. | Pipeline diagram and actual Desk input |
|8 | First Defurnishing Prototype | Actual SegFormer-B2,GroundingDINO-Tiny,SAM2.1-Tiny,SD1.5-inpainting +Canny ControlNet. Fits tested8GB profiles;residual/generated furniture,warping and holes remain. | Prior SD column in Desk comparison;caption it as partial prototype |
|9 | MVInpainter: Multi-View Removal Trial | Official F256/RAFT,isolated native runtime;real2/4/8view inference. Fixed edited first reference and masks are required. Show measured VRAM/time table. | Compact performance table |
|10 | Positive Result: Selective Removal | Official sample shoes removed across target views;generally coherent rug continuation. Remaining furniture was outside the mask;reference view is supplied and fixed. | `official-room8-contact-sheet.png`,crop to2–3before/after pairs for readability |
|11 | Difficult Case and Known Limitations | Desk still contains object-like shapes;consistency comparison is mixed. Flawed reference,large masks and hidden surfaces remain issues. MV GLB reuses old partial geometry. No ground-truth accuracy. | `desk-forward-comparison.png` or reverse;retain failure evidence |
|12 | Achievements and Next Research Steps | Working1A,real baseline reconstruction,reproducible tests and selective multi-view removal. Planned:clean reference/masks,overlapping owner captures,larger targets,3D architecture validation. Unity/mobile later. | Achieved/next table;60Python regression tests passed at latest snapshot |

For10slides,combine3+6 and7+8. Avoid inserting a separate literature-review
section unless requested;prioritize actual functionality,results and limitations.

## Verified quantitative results

### Matched Desk baseline (historical actual runs)

| Quantity | MoGe-2 | MapAnything ApacheV1 |
| --- | ---: | ---: |
| Views / long edge |1 /768 |2 /518 |
| Inference(s) |1.076596 |1.663934 |
| Worker total incl ZIP(s) |8.587577 |26.004281 |
| Peak PyTorch allocated(bytes) |1,188,314,112 |3,741,598,720 |
| Accepted points |437,300 |373,002 |
| Full triangles |209,168 |176,850 |
| Full GLB(bytes) |4,240,164 |3,609,748 |

Different input counts/resolutions mean this is a feasibility comparison,not a
controlled accuracy or speed ranking. Points may overlap/duplicate.
Source:`research/experiments/PHASE1_MULTIVIEW_001.md`.

### Initial defurnishing pilot

House v1:18.875475s;House v2:19.847204s;Desk2views:23.847807s;
Office:17.936025s. Maximum full-profile peak allocated3.2436GiB;no OOM.
These added-worker times exclude original reconstruction and final ZIP.
Source:`research/experiments/PHASE1B_003.md`. Do not compare them directly with
MV stage inference times;their processing scopes differ.

### MVInpainter-F256 (actual RTX4060 Laptop8GB)

All256px,FP16,50steps,seed42. GiB=2^30bytes.

| Run | MV inference(s) | Appearance worker total(s) | Peak allocated(GiB) | Peak reserved(GiB) |
| --- | ---: | ---: | ---: | ---: |
| Desk2views,forward |16.785 |59.607 |3.9259 |4.1641 |
| Desk2views,reverse |15.752 |54.781 |3.9259 |4.1641 |
| Official room4views |15.601 |56.037 |4.3716 |4.8418 |
| Official room8views |12.541 |31.715 |5.2610 |6.1699 |

No OOM on these profiles.8view whole-board sampled peak7.0781GiB includes desktop
and background allocations. Worker totals include imports,verification,loading,
RAFT,inpainting and image exports;exclude previous geometry,masks/reference
creation and later3D export. Single observations,not repeated benchmarks;do not
claim8views is intrinsically faster.2/4views are exploratory,outside documented
8–24frame fine-tuning range.

Optional speaker-note detail:pose-based RGB discrepancy at0–255 changed
55.390->62.013 forward and62.360->44.857 reverse versus actual matched SD256
without forced texture warp. Lower is lower discrepancy,**not accuracy**.
Different support sets and predicted poses/blur limit interpretation.
Source:`research/experiments/PHASE1B_004.md` and `phase1b-004/validation.json`.

## Actual asset inventory

The companion ZIP contains this document,selected existing screenshots/figures,
new actual model-output comparison sheets,and a SHA256 manifest. Model-output
sheets are results,not screenshots of a new MVInpainter web integration.

- `playground-ui.png`,`benchmark-ui.png`,`history-ui.png`,`model-status.png`:
  existing historical application screenshots/figures from this presentation folder.
- `rgb-00.png`,`depth-00.png`,`points.png`:existing actual reconstruction assets.
- `official-room8-contact-sheet.png`,`official-room4-contact-sheet.png`:
  actual supplied-view versus MV result pairs;first result is fixed edited reference.
- `desk-forward-comparison.png`,`desk-reverse-comparison.png`:columns are
  actual input,prior SD512+reprojection,matched SD256,MV256. Top edited row is fixed.

No new browser screenshots were taken for this handoff. For a fresh1A/1B UI
screenshot,use the current local app manually;do not use an old Lab screenshot
and label it1A.1A and1B remained unchanged during the MV trial.

## Optional screenshot/demo checklist

1. Open `http://127.0.0.1:8765/` for1A;choose English. Enter explicit demo
   dimensions,add a door/window/column,orbit to an informative cutaway view.
   Caption dimensions as **user-entered demo values**,not AI measurements.
2. Open `/phase1b` beside it to show the separate proposal/review helper.
   This page does not expose the latest offline MVInpainter pilot.
3. Open `/reconstruction` or `/lab` and select an existing completed case;
   capture RGB/depth/geometry and measured metrics. No new inference is needed.
4. Use actual contact/comparison sheets for removal results. Label generated
   hidden surfaces as inferred;show one success and one failure example.
5. Presentation should state Unity/iOS deployment,calibrated room dimensions and
   complete automatic textured empty-room reconstruction are future work.

The owner requested an authoring handoff,not a new deck or more development.
Leave the existing PPTX/PDF and the owner's modified presentation untouched.
