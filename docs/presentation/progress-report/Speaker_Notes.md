# SpaceLens speaker notes

Student: NGUYEN TRAN NGUYEN KHOI
Supervisor: Prof. Prasan Kumar Sahoo

## Slide 1: Low-Cost Mobile-Based 3D Room Reconstruction and Interactive Interior Design

Introduce SpaceLens as a research implementation project. This update presents Phase 1 feasibility and tooling rather than a completed mobile product.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 2: Project overview

The long-term system should support architecture customization, interior design and immersive visualization. Current implementation estimates visible surfaces. A complete room and reliable dimensions remain research goals.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 3: Development roadmap

Phase 1 now includes real model inference and experimental tooling. Later phases remain planned. Geometry quality and reference evaluation must precede mobile and design features.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 4: Phase 1 system architecture

FastAPI manages local datasets and sequential worker processes. Model-native adapters preserve predictions. CPU geometry processing exports PLY, GLB, depth, camera poses and partial room JSON. Three.js supports inspection. Metrics and manifests persist for repeatable evaluation.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 5: Six models execute real inference

Each working entry has pinned official source and verified weights. MoGe independent images are never called fused multi-view. DA3 S/B/L have relative scale. Pi3X BF16 failed on this Windows profile. VGGT-Omega returned HTTP401 GatedRepo. LoopVGGT is an optimization whose official guard rejects the available MapAnything backbone. Large and Pi3X weights have noncommercial restrictions.

Sources: https://github.com/microsoft/MoGe; https://github.com/facebookresearch/map-anything; https://github.com/ByteDance-Seed/Depth-Anything-3; https://github.com/yyfz/Pi3; https://github.com/facebookresearch/vggt-omega; https://github.com/Visionary-Laboratory/LoopVGGT

## Slide 6: Reconstruction Playground

The actual interface supports image inputs, model/checkpoint selection, precision, resolution, confidence settings and geometry options. The photograph and viewer evidence come from official demonstration images, not owner captures. The screenshot crop retains English interface controls.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 7: From RGB to visible 3D geometry

The same official Desk view pair supplies the RGB, predicted depth and DA3-Base reconstruction. Depth previews use percentile normalization. The 3D artifacts remain partial and contain holes. These are actual saved outputs, not accuracy evidence.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 8: Raw geometry, refinement and TSDF

The raw and TSDF screenshots use the two-view DA3-Base clean pilot. The refined screenshot is the same pilot and view gauge. Geometry options include statistical/radius outliers, voxel downsampling, depth consistency, mesh discontinuity checks, components and simplification. TSDF interpolates near observed support. It does not measure hidden walls.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 9: Automated sequential benchmarking

The captured configuration page belongs to the actual completed experiment. GPU workers run one model configuration at a time. CUDA OOM does not silently reduce settings. Cancellation, failed-only retry and allocator cleanup have actual execution evidence.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 10: Measured performance on the RTX 4060

Five joint two-view methods use the same official Desk pair, long edge280, three measured warm repeats after one cold warmup. Confidence quantile is0.2. Map/DA3 use BF16 and Pi3X usesFP16. GPU values are maximum PyTorch allocated peaks, not whole-system board memory. Total excludes process imports, queue and report/ZIP overhead. Different confidence distributions and scale prevent a geometry-quality ranking. MoGe has no joint two-view entry.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 11: Model and output resource costs

Weights use GiB and output uses MiB. Output includes saved run arrays, maps and geometry before retention, rather than GLB alone. Triangles describe the configured refined grid mesh. Counts cannot substitute for reconstruction accuracy. Energy samples include board background use, and monetary cost has no tariff/protocol, so no cost claim is made.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 12: Experiments and outputs remain traceable

A second full pilot also passed52/52 runs. The clean-source run used commit2be8323 with dirtyfalse and file hashes. The whole ZIP is210804653bytes. Exports and all39 measured 3D output sets passed E2E. Dataset manifests preserve order and SHA identities without duplicating images. The API/CPU suite has43 passing tests.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 13: Current reconstruction limitations

The official examples do not establish real-room generalization. Plane candidates are not verified wall/floor/ceiling labels. Unknown dimensions remain null. Omega access and Loop compatibility remain blocked. Higher resolutions and4â€“32views need measured memory tests. No mobile, Unity or iPhone result is claimed.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 14: Next steps and supervisor discussion

Propose the next milestone: a small owner-captured indoor evaluation set with independently measured dimensions or reference geometry and documented alignment. Discuss evaluation criteria before selecting a preferred model. Defer unseen geometry completion and mobile features until evidence supports the room representation.

Sources: SpaceLens LAB-001 report and clean-source-pilot.json

## Slide 15: Appendix: latency and memory

Same two-view experiment as slide10. Bars show inference means with sample standard deviation over three warm repeats. Peak GPU allocated memory uses the maximum of these repeats. This chart compares observed compute behavior only. Different precision and relative scale prevent accuracy ranking.

Sources: research/experiments/lab-001/clean-source-pilot.json
