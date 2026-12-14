# PHASE1C-002 — Better selected-object inpainting

14December2026,Asia/Taipei. **Survey only:** no new model installed,weight payload
downloaded,inference executed,UI modified or server restarted.1A/1B/1C remain as
implemented. Owner reports expansion20px is acceptable on their test;this is
qualitative feedback,not a controlled accuracy measurement.

## What the current implementation explains

1C dilates selected masks in the working image(up to1280px),then downsamples
image/mask to512long edge before SD1.5+ControlNet. For the actual1280x960 Desk
case,radius5 becomes approximately2model pixels;radius20 approximately8pixels.
Thus20px may cover residual object boundaries better. This does not prove whether
mask error,shadows,context or model bias caused a particular owner's result.
Existing evidence:two small pictures disappear with seams,while TV can be
regenerated. Config settings alone have not solved that case.

Current Canny edges are already removed inside the dilated mask. The next
experiment should compare noControlNet with the existing guide,not assume
increasing its strength will help. Preserving all unselected pixels is valuable,
but missed cables,shadows/reflections and mask fragments remain outside that edit.

## Source and weight audit

Pinned source revisions,model revisions,LFS sizes/hashes and four actual public
HEAD200checks are in [source-audit.json](phase1c-002/source-audit.json).
LFS hashes are publisher metadata,not locally verified downloaded bytes.
No inspected source establishes performance on this exact RTX4060 Laptop8GB.
Memory risk assessments below are engineering estimates,not measured peaks.

| Candidate | Official availability and role |8GB assessment / priority |
| --- | --- | --- |
| [LaMa big-lama](https://github.com/advimman/lama) | Image+mask completion without text prompt;official inference and model link | Best lightweight comparison candidate;test512/1024. No local VRAM/time evidence. Texture smear and wrong perspective remain possible. |
| [PowerPaint v2-1](https://github.com/open-mmlab/PowerPaint) | Released removal task prompts and BrushNet-based weights | Primary practical generative candidate:FP16,batch1,CPU offload and a minimal adapter. Not verified8GB. |
| [ObjectClear](https://github.com/zjx0101/ObjectClear) | Dedicated object/effect removal;released image+mask inference and FP16 weights | Most directly aligned newer removal/effect method;higher memory risk because SDXL plus image encoder/fusion. Requires measured offload pilot before promotion. |
| [BrushNet / BrushNetX](https://github.com/TencentARC/BrushNet) | Generic image+mask+text inpainting;published SD1.5/SDXL checkpoints and offloaded example | Useful reserve;generic generation is not automatically better at deleting objects. PowerPaint is the more task-directed first comparison. |
| [FLUX.1 Fill-dev](https://huggingface.co/black-forest-labs/FLUX.1-Fill-dev) |12B transformer,inpainting implementation and gated weights | Defer:12B FP16 weights alone are about24GB decimal,before other components.8GB needs substantial quantization/offload,not a demonstrated native fit. |

### LaMa: low-cost removal comparison

The [official README](https://raw.githubusercontent.com/advimman/lama/main/README.md)
provides legacy Torch1.8 setup and redirects broken Yandex weights to the author's
GoogleDrive folder. Source is [Apache2.0](https://github.com/advimman/lama/blob/main/LICENSE).
The binary/checksum/download entitlement at that folder was **not** verified here.
Do not silently use an arbitrary TorchScript mirror and call it the original.
Older source dependencies warrant a separate environment or a documented port.
Prioritize plain walls/floors and repeated textures;do not promise geometry recovery
behind large furniture. LaMa also generates inferred content;it is not ground truth.

### PowerPaint v2-1: practical task-directed candidate

The [official release](https://huggingface.co/JunhaoZhuang/PowerPaint-v2-1) is public
and ungated. Metadata lists BrushNet weights3,544,366,408bytes,learned text
weights492,401,329bytes and base UNet3,438,354,725bytes. These are storage sizes,
not VRAM requirements. SourceMIT;weight cardApache2.0;underlying SD/base-model
conditions require separate attention.

The [controller](https://github.com/open-mmlab/PowerPaint/blob/main/app.py) uses
learned `P_ctxt` versus `P_obj` task tokens for removal. Its dependencies pin
Diffusers0.27.0/Transformers4.28.0,conflicting with current1C runtime versions.
Do not copy the complete Gradio app:it eagerly loads other tools and calls
`.to(cuda)` after enabling offload. Build a minimal isolated removal adapter,
retain learned tokens/weights and check loading diagnostics. First measure the
released base configuration;do not silently replace its base model to save memory.

### ObjectClear: strong research fit,heavier execution risk

[Official inference](https://github.com/zjx0101/ObjectClear/blob/main/inference_objectclear.py)
uses FP16 optionally,20steps,guidance2.5 and512short side;it moves the pipeline
directly toCUDA. It is not an official8GB recipe. The
[custom pipeline](https://github.com/zjx0101/ObjectClear/blob/main/objectclear/pipelines/pipeline_objectclear.py)
includes SDXL UNet,two text encoders,an image prompt encoder and fusion module.
Inspected FP16 component files total approximately7.82GB decimal before runtime
activations and decode temporaries. This is not a measured VRAM number.

[Weights](https://huggingface.co/jixin0101/ObjectClear) are public/ungated;
FP16UNet5,135,178,536bytes and fusion28,348,576bytes both returned HEAD200.
Card has no license field;source uses [S-Lab1.0 noncommercial terms](https://github.com/zjx0101/ObjectClear/blob/main/LICENSE).
Base component terms need separate audit. Dependencies are largely unpinned;
custom modules need import/offload verification in their own environment.

Its attention-guided fusion can target effects beyond the supplied object mask.
Our strict outside-mask composite could suppress that intended effect removal.
Preserve raw model output and provide any extended effect mask as a reviewable
proposal;never silently edit outside the user's approved effective region.

### Reserve options

BrushNet's official example explicitly enables CPU offload,but the repository
requires its custom Diffusers fork;SDXL/SD1.5 checkpoints are distinct. Source is
Apache2.0 with third-party exceptions and base weights have separate conditions.
BrushNetX is linked by its README;no additional payload audit or8GB claim here.

FLUX Fill's [card](https://huggingface.co/black-forest-labs/FLUX.1-Fill-dev) requires
an access agreement and lists noncommercial model terms;metadata access is not
weight access. No agreement was accepted and no gated payload fetched. Community
low-VRAM workflows do not prove this laptop's compatibility or quality.
MVInpainter remains relevant to multi-view research;the earlier pilot showed
mixed results and a required edited reference. It is not the first replacement
for this single-image1C use case.

## Improvements to test alongside models

These are proposals,not changes already installed in the demo:

1. **Mask editing and scale:** add brush/erase correction,relative radius and
   explicit preview for cables/shadows. Compare current radius20 with a separately
   named adaptive/manual mask. Larger masks also remove useful background context.
2. **Local contextual crop:** crop a padded region around selected objects,retain
   enough wall/floor context,then run512or768and map back precisely. This can
   allocate more model pixels to a small target than resizing the entire room.
   Crop bounds,resize and paste transforms must be saved. Large targets may gain
   little;never crop away the structural evidence required for completion.
3. **Boundary blending:** fully replace the object core;feather only within a
   user-approved outer transition ring. A globally blurred alpha can mix original
   object pixels back into the result. Keep original outside that ring exact.
4. **Guidance ablation:** SD1.5 without ControlNet versus current pipeline,on
   identical masks/crops. Do not reuse furniture edges as architectural guidance.

## Proposed1C integration and pilot

Add an interchangeable removal adapter taking RGB,effective binary mask and
explicit config;return raw prediction,composite,timing/VRAM/settings/provenance.
Retain DINO/SAM instance selection and current SD-ControlNet as reference option.
Keep1A/1B unchanged. Any new model selection UI follows a successful measured
pilot;this survey does not enable new options or promise improvement.

Practical ordering:LaMa baseline,PowerPaint v2-1,then ObjectClear if memory/time
budget permits. The priority is a proposal for owner acceptance,not authorization
to install/run all surveyed models. Use independent environments and sequential
GPU lease;unload segmentation before inpainting. No training.

Matched evaluation should separate **model** and **mask/crop** changes:

- Fix source image,selected IDs and exact saved radius20mask;run reference and
  candidates on the same working coordinates. Start with TV,small pictures and
  a chair/table. Include a difficult case rather than only favorable patches.
- Separately test crop/mask variants,each with a fresh ID and explicit resolution,
  seed,precision,steps and offload settings. No silent fallback after OOM.
- Compare contact sheets for residual/new objects,wall/floor continuity,seams,
  shadows and unselected preservation. Record manual ratings as subjective review,
  not accuracy. No ground-truth geometry/empty-room reference exists here.
- Measure peak allocated/reserved VRAM,total board sampling if available,model
  inference and complete removal worker time,working/export sizes. Keep failed
  runs. Publish only actual measurements after execution.

No speed,VRAM or quality results for these new candidates were measured in this
survey. Existing1C measurements remain in PHASE1C.md;the owner's20px feedback
does not establish a benchmark result or justify a fabricated improvement claim.
