# Phase 1 candidate review — verified 2026-12-06

This is the scoped model review requested for PHASE1-001. It does not claim a
completed system-wide/mobile technical survey. Only MoGe-2 is being executed.
No benchmark numbers from third-party tables are reproduced as local results.
GPU minima are not invented: memory depends on checkpoint, resolution and views.

## Microsoft MoGe-2

[Official source](https://github.com/microsoft/MoGe),
[paper: MoGe-2, arXiv:2507.02546](https://arxiv.org/abs/2507.02546).
One RGB image produces camera-space metric point/depth maps, validity mask,
estimated normalized intrinsics and optional normals. Official checkpoint
choices are ViT-L, ViT-L Normal, ViT-B Normal and ViT-S Normal. This baseline
uses [ViT-S Normal](https://huggingface.co/Ruicheng/moge-2-vits-normal), whose
checkpoint card declares MIT; source is MIT with Apache-2.0 DINOv2 components.
Pinned MoGe-2 source supports Python >=3.9, PyTorch >=2, torchvision, NumPy,
SciPy, OpenCV and the pinned utils3d dependency. Training/UI dependencies are
unnecessary for the adapter. Current upstream main also contains MoGe-3 and
additional dependencies, so installing moving main would change the experiment.
The small model and adjustable token budget suit an initial 8 GB GPU trial;
actual resource measurements are in the experiment record, not guaranteed here.
Indoor suitability: directly supplies visible metric geometry without known
intrinsics. Limitations: learned scale/FOV, occlusion, mirrors, thin boundaries
and unseen surfaces; no complete room topology or measured dimensional accuracy.

## Depth Anything V2 Metric Indoor

[Official source](https://github.com/DepthAnything/Depth-Anything-V2),
[metric branch instructions](https://github.com/DepthAnything/Depth-Anything-V2/tree/main/metric_depth),
[paper: arXiv:2406.09414](https://arxiv.org/abs/2406.09414).
RGB input produces metric Z-depth; point clouds additionally require a camera
model. Hypersim indoor checkpoints are Small, Base and Large, distinct from
relative-depth checkpoints and VKITTI outdoor weights. The indoor usage example
sets max_depth=20 m. Dependencies include PyTorch, torchvision and OpenCV; CUDA
memory must be profiled per encoder/input size, with no verified minimum here.
Indoor fine-tuning makes it a useful depth comparator, but it does not return a
closed room, semantic layout or measured camera pose. Domain shift and unknown
intrinsics/scale accuracy remain concerns. Repository code is Apache-2.0;
root README differentiates Small Apache-2.0 from Base/Large CC-BY-NC-4.0. The
exact [metric Small](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-Hypersim-Small),
[Base](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-Hypersim-Base)
and [Large](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-Hypersim-Large)
cards currently declare Apache-2.0. Record that upstream ambiguity; do not assume
one weight license applies to all variants or redistribute without clarification.

## uLayout

[Official source](https://github.com/JonathanLee112/uLayout),
[paper: arXiv:2503.21562](https://arxiv.org/abs/2503.21562).
Perspective/panoramic RGB inputs are unified through equirectangular processing;
outputs describe layout boundaries/corners rather than dense textured scene
surfaces. The README supplies three checkpoint names (`best_mp3d.pth`,
`best_pano_plus_whole_st2d3d.pth`, `best_st2d3d_plus_whole_pano.pth`) through
the authors' linked Drive folder. Dependencies use Python 3.10, torch 2.2.0,
NumPy 1.26.4, Hydra, OpenCV, SciPy, Open3D and PerspectiveFields preprocessing.
No universal GPU/VRAM minimum was established in the reviewed instructions.
MIT covers the repository; a distinct pretrained-weight license was not found
in the reviewed README, so checkpoint reuse terms need confirmation. Dataset
access/licensing is separate. It is a promising layout comparator after dense
geometry works. Layout priors, alignment/horizon preprocessing, limited field
of view and Manhattan-like indoor assumptions can misrepresent irregular rooms;
predicted full boundaries must not be presented as fully observed measurements.

## MapAnything

[Official source](https://github.com/facebookresearch/map-anything),
[paper: arXiv:2509.13414](https://arxiv.org/abs/2509.13414).
Accepts one/multiple images and optional intrinsics, poses or depth. Predicts
metric world/camera point maps, Z/ray depth, intrinsics, camera poses and masks.
Current weights include `facebook/map-anything` (CC-BY-NC-4.0) and
`facebook/map-anything-apache` (Apache-2.0), plus explicit v1 variants. Source
code is Apache-2.0. Python >=3.10, PyTorch/torchvision, UniCeption, Hydra,
OpenCV, Hugging Face and geometry utilities are involved; optional extras add
many unrelated models and should not be installed for this baseline. The
official example offers mixed precision and memory-efficient minibatching;
VRAM grows with views/resolution, with no verified 8 GB configuration here.
Multi-view geometry/calibration inputs make it a future indoor sequence
candidate. Learned metric scale, correspondence ambiguity, occlusion and
cross-view inconsistency still require evaluation. A reconstructed point map
does not itself provide an editable semantic room or reliable hidden surfaces.
No MapAnything checkpoint was downloaded or executed in this task.

## VGGT

[Official source](https://github.com/facebookresearch/vggt),
[paper: arXiv:2503.11651](https://arxiv.org/abs/2503.11651).
One or more RGB views yield camera intrinsics/extrinsics, depth, point maps,
confidence and optional tracks. Official weights include `facebook/VGGT-1B`
and `facebook/VGGT-1B-Commercial`. Current code uses the custom
[VGGT License](https://github.com/facebookresearch/vggt/blob/main/LICENSE.txt);
the original checkpoint remains noncommercial, while the separately gated
commercial checkpoint has its own permitted-use terms. Do not call the code
MIT/Apache or treat both weight licenses as identical. Core requirements pin
torch 2.3.1, torchvision 0.18.1 and NumPy 1.26.1, with Pillow, Hugging Face,
einops and safetensors. The example selects bf16 on compute capability >=8.0;
memory depends strongly on view count and no local minimum is established.
It is a multi-view camera/geometry comparator. Single-view results are not a
validated metric-room solution; scale needs an explicit evaluation/calibration
policy. Difficult correspondences, occlusions and incomplete coverage remain.
No VGGT weights or optional visualization/training stack were installed.

## Baseline decision

The owner requested MoGe-2 first. Choose its official small normal checkpoint
for a low-memory starting point on the observed RTX 4060 Laptop 8 GB; retain a
model-neutral prediction contract and explicit native coordinate/scale metadata.
If CUDA fails, diagnose the installed wheel/driver, then try mixed precision and
resolution level 0 before another model. This is a scoped implementation choice,
not a claim MoGe-2 beats the other candidates on this room.
