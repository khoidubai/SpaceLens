# LAB-001 official model survey and registry

Verified on Windows, 2026-12-07 Asia/Taipei. Exact immutable facts live in `configs/models.json`.

| Model | Source pin | Checkpoint pin | Bytes | Code / weights license | Actual state |
| --- | --- | --- | ---: | --- | --- |
| MoGe-2 ViT-S Normal | `07444410f1e33f402353b99d6ccd26bd31e469e8` | `26b477f41595707c5db6770294c0d1721e8ed4ed` | 140550416 | MIT / MIT | Executed: 1/2-view 280 profile |
| MapAnything Apache V1 | `3d10cf7a3016fc0f9bb13a071ee66c47b10be0d9` | `59bcb2c461d5439939f91e5608877db5c58363eb` | 2253444224 | Apache-2.0 / Apache-2.0 | Executed: 1/2-view 280 profile |
| DA3-SMALL | `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` | `e08cab65ca0ec38e7826075418411ab90cab4da3` | 137248940 | Apache-2.0 / apache-2.0 | Executed: 1/2-view 280 profile |
| DA3-BASE | `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` | `f4a6c9b3c95e41c82048423d3493a81ec3fa810e` | 541518028 | Apache-2.0 / apache-2.0 | Executed: 1/2-view 280 profile |
| DA3-LARGE | `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` | `c54c26b16ec04d218e8d584ecf4bce082a9fcc20` | 1643843860 | Apache-2.0 / cc-by-nc-4.0 | Executed: 1/2-view 280 profile |
| Pi3X | `a65e87ee9fb84ee4fd7a15ff8d8a26d16119da99` | `bb1deea4d7423de5b30691739cb451a3f57dc1d5` | 5440325620 | CC-BY-NC-4.0 / cc-by-nc-4.0 | Executed: 1/2-view 280 profile |
| VGGT-Omega 416 Reproduction | `48b23c8ce72c9a8fcf987f0d7f43d8e4870759f6` | `1041e80fc0e911235d3426b0a3d9a81075111a53` | 4576703488 | VGGT-Omega License; see official LICENSE / other | HTTP 401 Unauthorized / GatedRepo; official access approval required |
| VGGT-Omega 512 | `48b23c8ce72c9a8fcf987f0d7f43d8e4870759f6` | `1041e80fc0e911235d3426b0a3d9a81075111a53` | 4576706117 | VGGT-Omega License; see official LICENSE / other | HTTP 401 Unauthorized / GatedRepo; official access approval required |

## Sources and implementation evidence

- [MoGe official source](https://github.com/microsoft/MoGe) and [MapAnything official source](https://github.com/facebookresearch/map-anything): preserved original isolated runtimes and source/weight pins. Map Apache V1 is the smaller release used here.
- [DA3 official source](https://github.com/ByteDance-Seed/Depth-Anything-3) and [DA3-Base model card](https://huggingface.co/depth-anything/DA3-BASE): native official config/network, InputProcessor and OutputProcessor; strict safetensors loading. We use the native depth/pose network path rather than the API module that eagerly imports optional COLMAP/3DGS exporters. Original import failed for missing addict; only required dependencies were installed. No vendor network changes or substituted weights. Plain S/B/L have relative scale. Small/Base are Apache-2.0; Large weights are CC-BY-NC-4.0.
- [Pi3 official Pi3X source](https://github.com/yyfz/Pi3) and [Pi3X checkpoint](https://huggingface.co/yyfz233/Pi3X): full checkpoint is strict-loaded before official disable_multimodal() for RGB-only input. Parameter count is the remaining active model after disabling modality branches. BF16 actually failed with `RuntimeError: No available kernel. Aborting execution.` in the upstream FLASH_ATTENTION branch on this Windows wheel. Explicit FP16 runs succeeded through the supported native attention path; the registry therefore disables BF16 here. Code/checkpoint are CC-BY-NC-4.0.
- [VGGT-Omega source](https://github.com/facebookresearch/vggt-omega) / [checkpoint card](https://huggingface.co/facebook/VGGT-Omega): source commit and both checkpoint sizes/SHA are recorded, but the actual unauthenticated checkpoint request returned HTTP 401 Unauthorized / GatedRepo. Manual repository access approval is required. The custom license is recorded as `other`; no access terms were accepted and no successful integration/inference is claimed.
- [LoopVGGT official project](https://visionary-laboratory.github.io/LoopVGGT/) / [source](https://github.com/Visionary-Laboratory/LoopVGGT), commit `6d23a27341ff3c8313f9cf477a07ed3d7730d589` (MIT): attempted official MapAnythingPairEulerLoop attachment, rejected with `expected released 16-block fusion with taps [7, 11]` for the available Apache V1 checkpoint. DA3 wrapper requires Giant 40 blocks, not these S/B/L checkpoints; Pi3 wrapper is not validated for Pi3X. Disabled compatibility configuration, no performance claim.

## Environment and geometry conclusions

New Windows runtime locks are in environments/windows/da3 and environments/windows/pi3x. Python 3.12.10, torch 2.7.1+cu128 / torchvision 0.22.1; DA3/Pi use NumPy 1.26.4. Map retains NumPy 2.1.3. No nvcc was installed and no custom FlashAttention/CUDA extension was compiled. CUDA wheel inference succeeded without them.

EXIF is canonicalized before model preprocessing; returned pixel intrinsics and rigid camera-to-world transforms are validated, then expressed in the first camera gauge. OpenCV right/down/forward PLY/maps convert to glTF with diag(1,-1,-1); no arbitrary recentering/rescaling modifies exports. Grid mesh discontinuities remain unbridged. Concatenated overlapping raw surfaces can double up and fragment; explicit confidence/outlier/consistency refinement and TSDF provide inspectable alternatives, never unseen-surface measurements.

There is no gravity/calibration/closed layout evidence. Relative DA3 room dimensions remain unavailable; learned-scale models return partial room candidates with null dimensions and unclassified planes. Plane residuals, pixel consistency and boundary/component counts diagnose predicted geometry only. Complete-room coverage, ground-truth accuracy, 4–32-view feasibility and macOS GPU execution remain unmeasured. Larger profiles may OOM; benchmarks preserve their explicit settings and record the actual failure.

Next survey: collect owner same-room overlapping captures, calibrated scale/gravity/reference geometry; verify camera reprojection and view-indexed plane merging, then research editable parametric constraints before implementing hidden structure or mobile deployment.
