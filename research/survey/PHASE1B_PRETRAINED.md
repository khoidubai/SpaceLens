# PHASE1B-002 — Pretrained automatic room defurnishing survey

Reviewed: 2026-12-14, Asia/Taipei. Owner request: phone photographs of a furnished
room -> automatically completed, textured empty3D room. Preserve1A independently.
This supersedes the earlier proposal to stop at a simple-material shell. Optional
correction is useful, but entering every dimension is not the generation method.

Subsequent execution: owner approved the core stack and actual isolated GPU
pilots were performed. Memory passed,empty-room quality failed; integration held.
See [PHASE1B_003.md](../experiments/PHASE1B_003.md). The survey below records the
pre-execution assessment and must not be read as the latest execution status.

## Recommendation and evidence boundary

No inspected complete pipeline is verified to run this entire task on the owner's
RTX4060 Laptop8GB. Recommend a **geometry-guided composition of pretrained
components**, with an optional MVInpainter research branch after a memory pilot.
Do not present segmentation or a cleaned2D image as successful empty3D output.

This survey verified public repository revisions, checkpoint listings and six
pinned checkpoint HEAD requests (HTTP200). It did not download checkpoint
payloads, install dependencies, run new inference or measure reconstruction quality.
Source audit: [machine-readable metadata](phase1b-pretrained-source-audit.json).
Listed bytes/hashes are publisher metadata, not locally verified downloaded bytes.
No binary download has been checksummed by this task.

Read-only host query: RTX4060 Laptop,8188MiB total,681MiB used at observation,
driver621.14,34,124,718,080 bytes physical RAM. Available memory fluctuates.
Existing MapAnything two-view evidence is about3.74 billion allocated bytes;
this does not include future segmentation/diffusion and proves no new configuration.
Never add all stages' individual peaks and label that a measured pipeline peak.

## Complete methods and research alternatives

| Candidate | Public runnable code / weights | Fit for this task and8GB evidence | Disposition |
| --- | --- | --- | --- |
| [Matterport X-Ray Vision,2025](https://matterport.github.io/defurnishing-with-x-ray-vision/) | Inspected repository is a project website; no Python inference/checkpoints/releases found | Joint mesh/panorama defurnishing is closely matched; input includes mesh and360 panoramas, not just four perspective photos. No verified8GB execution | Method reference; not an installable pretrained adapter |
| [Matterport panorama defurnishing,2024](https://github.com/matterport/automatic-defurnishing-of-indoor-panoramas) | Inspected website tree likewise has no Python/checkpoints/releases | Panorama image task; not a complete3D mesh solution | Reference only |
| [MVInpainter-F](https://github.com/ewrfcas/MVInpainter) | Inference code,256/512 removal checkpoints and auxiliary weights available | Learned multi-view completion; requires masks and an edited reference. No inspected official8GB measurement | Most relevant pretrained multi-view candidate, conditional pilot |
| [SeeingThroughClutter,3DV2026](https://github.com/rioak/seeing-through-clutter) | Code exists; composes external models/API rather than supplying one empty-room checkpoint | Single-view structured scene decomposition; full stack includes object reconstruction unnecessary for deleting furniture. No verified8GB execution | Do not integrate wholesale |
| [NeRFiller](https://github.com/ethanweber/nerfiller) | Code plus pretrained inpainting priors; scene-specific NeRF fitting required | Paper discusses fitting a configuration in16GB, not8GB; not a feed-forward room checkpoint | Defer |
| [SPIn-NeRF](https://github.com/SamsungLabs/SPIn-NeRF) | Code/LaMa prior; posed images, masks and per-scene fitting | Not a general pretrained empty-room model; no inspected8GB guarantee | Research reference, not first integration |
| [ProPainter](https://github.com/sczhou/ProPainter) | Code and official release weights | Video inpainting. Published estimate:640x480,50frames,FP16 about6G;320x240 about2G. These are upstream estimates, not measurements here | Useful if owner later supplies continuous video; not equivalent to sparse four-corner photos |

Matterport's checked website revisions are58f2a1f and15d323f2. Their public trees
contain59/89 files, zero Python files/checkpoint paths and zero releases. This is
an observation about those repositories, not proof that no other/private release
exists. Their specialized segmentation/inpainting weights were not obtained.
Generic public ControlNet cannot be called a reproduction of their trained system.

MVInpainter source323d7f6c and HF weights76efe783 provide a reproducible starting
point. README examples use24frames; a256px2/4-view pilot would be a distinct,
untested configuration. Source permits an nframe argument but sampler/frame
grouping, reference handling and positional limits need validation. The supplied
test script also loads CLIP ViT-H and LPIPS onto the GPU for evaluation; these
should be separated from generation for a low-memory adapter. It imports training
utilities and legacy MMFlow/MMCV. These are code-review findings, not achieved
optimizations. See [inference source](https://github.com/ewrfcas/MVInpainter/blob/323d7f6ce3f73b0f263eb7f07dc48aefa6f27f34/test_removal.py)
and [dependencies](https://github.com/ewrfcas/MVInpainter/blob/323d7f6ce3f73b0f263eb7f07dc48aefa6f27f34/requirements.txt).

SeeingThroughClutter's inspected source calls an external GPT vision API; its
FLUX-Kontext path usesINT8 transformer weights, a1024px input and `.to(cuda)`
with model CPU-offload commented out. Setup adds Hunyuan3D,Kaolin,nvdiffrast.
Public code has no detected top-level license, and FLUX weights are gated.
Do not upload private room photos, copy its key-in-Python-file convention, or
infer local8GB support from the paper. Sources:
[image removal](https://github.com/rioak/seeing-through-clutter/blob/ab66dd6d52c7e7ef65870285c0e5a4b426bfb498/vlm_proposal/scene_inpainting.py),
[VLM calls](https://github.com/rioak/seeing-through-clutter/blob/ab66dd6d52c7e7ef65870285c0e5a4b426bfb498/vlm_proposal/prompt_llm.py).

NeRFiller's16GB statement is in its
[paper](https://openaccess.thecvf.com/content/CVPR2024/papers/Weber_NeRFiller_Completing_Scenes_via_Generative_3D_Inpainting_CVPR_2024_paper.pdf).
Do not turn it into an8GB minimum/maximum claim. NeRF fitting is per-scene
optimization, distinct from pretraining a foundation model, but still adds an
unapproved training/optimization workflow to this project.

## Practical pretrained components

All feasibility labels below are engineering judgments for isolated inference,
not measured VRAM or guaranteed fit. Use one GPU stage at a time.

| Component / exact checkpoint | Purpose | Access and license evidence |8GB assessment |
| --- | --- | --- | --- |
| [GroundingDINO Tiny](https://huggingface.co/IDEA-Research/grounding-dino-tiny) | Find requested furniture classes automatically | Public safetensors,689,359,096 bytes,HEAD200; card Apache2.0 | Strong pilot candidate; single image/bounded resolution; use Transformers path to avoid original custom-op build where possible |
| [SAM2.1 Hiera Tiny](https://huggingface.co/facebook/sam2.1-hiera-tiny) | Turn detections into precise instance masks | Public safetensors155,908,064 bytes,HEAD200; code/checkpoints Apache2.0 | Strong pilot candidate;38.9M parameters is not a VRAM measurement. SAM alone does not decide what is furniture |
| [SegFormer-B2 ADE20K](https://huggingface.co/nvidia/segformer-b2-finetuned-ade-512-512) | Wall/floor/ceiling/opening semantic support | Public110,000,905-byte pytorch_model.bin,HEAD200; card license `other`, original NVIDIA research/evaluation license | Small semantic candidate; use512px. Research license provenance needs retaining; do not advertise unrestricted redistribution |
| [LaMa big-lama](https://github.com/advimman/lama) | Deterministic masked-image completion comparison | Apache2.0 repository; author README replaces broken Yandex links with GoogleDrive. Binary access/checksum not verified here | Low-memory/CPU comparison candidate; no multi-view guarantee, can smear large hidden regions |
| [SD1.5 Inpainting](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-inpainting) | Learned appearance completion of masked backgrounds | Public maintained mirror; FP16UNet1,719,154,104 bytes,HEAD200, plus VAE/text encoder; CreativeML OpenRAIL-M | Preferred generative pilot at512px,batch1,FP16 with CPU offload available; not guaranteed empty-room or cross-view consistency |
| [ControlNet1.1 Canny](https://huggingface.co/lllyasviel/control_v11p_sd15_canny) | Guide image completion using rendered architecture edges | Public FP16weights722,598,642 bytes,HEAD200; OpenRAIL metadata | Test one ControlNet with compatible SD1.5 inpainting; neither whole-pipeline peak nor structural accuracy measured |
| [ControlNet1.1 Inpaint](https://huggingface.co/lllyasviel/control_v11p_sd15_inpaint) | Alternative mask/image conditioning | Public FP16weights listed; OpenRAIL metadata | Optional ablation; not the same as Canny structural guidance; do not load both by default |

The SD checkpoint is a maintained mirror of the former Runway release; record
that provenance instead of asserting original-author hosting. Weight disk sizes
are not activation memory. Some checkpoints use pickle/bin/zip containers; future
loaders must pin provenance, verify downloaded hashes and use restricted loading
where compatible. No model payload was executed during the survey.

[SAM2 installation](https://github.com/facebookresearch/sam2#installation)
requires Python>=3.10,torch>=2.5.1 and recommends WSL on Windows. Its reported
FPS is onA100, not this laptop. Prefer an isolated image-inference pilot; do not
promise sparse-photo video tracking works across large viewpoint changes.
[Diffusers memory guidance](https://huggingface.co/docs/diffusers/optimization/memory)
documents CPU offload/attention/VAE strategies; this supports a test plan, not a
claimed8GB benchmark. RAM capacity alone does not prove successful offload.

Licenses are component-specific: MVInpainter/NeRFiller source Apache2.0, but
MVInpainter HF card has no license field; underlying SD/AnimateDiff/RAFT terms
must be recorded before distribution. SPIn-NeRF top-level
[license](https://github.com/SamsungLabs/SPIn-NeRF/blob/master/LICENSE.md) is
CC-BY-NC-SA4.0; ProPainter code/models use
[S-Lab1.0 noncommercial terms](https://github.com/sczhou/ProPainter/blob/main/LICENSE).
SegFormer original [license](https://github.com/NVlabs/SegFormer/blob/master/LICENSE)
limits use to research/evaluation. Availability is not blanket production approval.

## Proposed1B integration — automatic output, independent1A

Recommended experiment stack: retained MapAnything/MoGe geometry, SegFormer-B2
architectural labels, GroundingDINO-Tiny +SAM2.1-Tiny furniture masks, and
geometry-guided SD1.5-inpainting +one Canny ControlNet. LaMa is a comparison;
MVInpainter-F is the optional learned multi-view alternative after its memory
and dependency pilot. This is a proposal, not an accepted or installed stack.
No new model training is required to begin the feasibility experiments.

1. **Immutable raw scene.** Use existing actual reconstruction on original
   overlapping views, retaining camera poses/intrinsics, raw geometry and scale
   provenance. Do not infer poses exclusively from independently generated images.
2. **Automatic semantics.** Detect furniture classes and refine masks. Protect
   architecture using semantic evidence; reconcile masks in3D with visibility
   and depth checks. Ambiguous built-ins/columns must remain uncertain rather
   than deleting all non-wall pixels indiscriminately. No required manual boxes.
3. **Empty geometry completion.** Remove furniture-labeled support and fit
   architectural surfaces from remaining evidence. Extend/intersect compatible
   surfaces to complete occlusions automatically as hypotheses; preserve real
   openings and nonrectangular structure. This is new SpaceLens work, not a
   capability supplied by the inpainting checkpoint. A completed surface has
   provenance `inferred`, never `observed` simply because it looks plausible.
4. **Learned appearance completion.** Render completed mesh depth/normals/edges
   into original cameras. Use clean-geometry edges for ControlNet, with masks and
   original unmasked pixels retained. Never guide with furniture edges from the
   raw photo. Generate an anchor completion, reproject accepted texture into
   other views/one UV atlas, then fill remaining holes with visibility-aware
   blending. Same random seed across views is not a consistency algorithm.
   Run optional MVInpainter against this branch, not as an assumed improvement.
5. **Validate/export3D.** Inspect the textured mesh from input and novel views,
   check seams, structural drift, missing surfaces and remaining objects. Keep
   raw furnishedGLB and completed emptyGLB separately. No fake result if a stage
   fails; expose partial/failed state and actual metrics.
6. **Optional editor correction.**1A stays at `/` and `/room-editor`, unchanged
   with its existing draft.1B retains a separate tab and compares raw/empty3D.
   Only transfer a new independent copy.1A's rectangular contract cannot encode
   every possible completed room; offer transfer only when representable, or
   explicitly label a user-approved approximation. Keep the original completed
   mesh; never silently flatten it to a generic box to satisfy the editor.

Keep current `ModelAdapter/Prediction` and room1.0 contracts intact. Propose new
`ml/defurnishing/` stage interfaces and a separate result schema, plus a1B worker
orchestrator alongside `services/api/visual_demo/proposals.py`. The existing
proposal helper is evidence/review support, not the decluttering implementation.
Store mask/resize/camera transforms, labels, source triangle IDs, inferred-face
provenance, checkpoint/source hashes, prompts/seeds, raw-run lineage and settings.
`room.json` must distinguish estimated/unknown dimensions and calibration status.
Unknown extent is compatible with an explicit generated hypothesis, not a claim
of a measured full room. Generated background images are intermediate predictions,
not captured inputs or ground truth.

## Runtime isolation and feasibility pilot to implement next

- Preserve `.venv-moge2`, MapAnything and Lab environments/locks. Create separate
  segmentation and diffusion environments after stack acceptance and import
  checks; pin exact dependencies/weights. Test native Windows library routes
  first. MVInpainter needs its own legacy runtime (README Python3.8,torch2.1.2,
  diffusers0.29.2,MMCV/MMFlow); modernizing it is work, not a pip upgrade in MoGe.
- Reuse host `services/api/lab/common.py::gpu_lease` and subprocess lifecycle:
  finish/unload reconstruction, then segmentation, then diffusion. Hold the host
  GPU lease across any optional WSL worker; Windows and Linux file locks cannot
  be presumed interchangeable. No WSL setup/system change is part of this survey.
- Proposed fixed pilots: masks one image at a time; SD512px,batch1,FP16,one
  ControlNet,explicit offload; MVInpainter256px,2 then4 genuine views with explicit
  nframe and reference policy. These are unmeasured proposed configurations.
  Never duplicate captures to invent more views or silently change a profile
  on OOM. Record failure, then schedule a separately named lower-budget run.
- Use permitted real-scene sample photographs with source/license manifests,
  then owner's overlapping captures when available. At least test moderate
  furniture, heavy occlusion, openings/columns and reflective/textureless scenes.
  Do not call the existing Desk pair whole-room validation.
- Record GPU allocated/reserved and process/board usage where available, RAM,
  disk bytes, stage timing, total including load/offload/export, masks, removed
  support and inference failures. Derive coverage only under a documented
  definition. No accuracy scores without aligned empty reference geometry/photos.
- Evaluate whether objects are actually absent in3D, architecture retained,
  generated texture coherent on orbit and optional1A transfer preserves manual
  drafts. Compare LaMa/SD/optionalMV using matched inputs and fixed settings.
  Publish failures and generated-region maps as well as successful screenshots.

Proceeding beyond this survey requires implementing and executing these pilots;
there is no measured defurnishing runtime, VRAM peak or accuracy result yet.
