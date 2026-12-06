# PHASE1-001 — official indoor sample, MoGe-2 ViT-S Normal

Date: 2026-12-06, Asia/Taipei. Executed Windows research baseline, not a
benchmark comparison or a full-room reconstruction result.

## Reproducible inputs

- Source baseline commit: `af16df6907f0c20458a855da345414889c5483a7`.
  Both original runs report a clean source tree. The dependency lock at that
  commit is the environment snapshot for those runs. Later schema tooling is
  recorded in the updated lock, without changing these recorded measurements.
- Official MoGe-2 source: `07444410f1e33f402353b99d6ccd26bd31e469e8`.
- Checkpoint: `Ruicheng/moge-2-vits-normal`, revision
  `26b477f41595707c5db6770294c0d1721e8ed4ed`; 140,550,416 bytes;
  SHA-256 `79a16621928c2bf0ed04659218c55c01075e950507f40bb3332fb4c873d3e1dc`.
- Photo: official `example_images/01_HouseIndoor.jpg` at the pinned source.
  SHA-256 `3eb519bc68d4262af0c68166ca69e786cac5f6656a1083f4c585c4a94005c859`.
  Distributed in the MIT-licensed upstream repository; separate photo-specific
  authorship/rights metadata is not supplied. Used locally as the official test
  sample, not acquired as a private capture or redistributed dataset.
- Input: 1500x1000 original, EXIF-oriented/resized to 768x512 RGB; lossless
  canonical pixels in input_rgb.png. JPEG output is only a lossy preview.
- Seed 42, deterministic algorithms, mixed FP16, resolution level 2 = 1,733
  tokens from model range [1200,3600]; mesh stride 2; no decimation in runs 001/002.
- Hardware: RTX 4060 Laptop (8,188 MiB), i9-14900HX, Windows 11, Python 3.12.10,
  torch 2.7.1+cu128, torchvision 0.22.1+cu128, CUDA runtime 12.8, driver 621.14.
  Full inventory and exact locks are tracked separately.

## Executed commands

```powershell
python scripts/prepare_moge2.py
.\.venv-moge2\Scripts\python.exe -m pip check
.\.venv-moge2\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-moge2\Scripts\python.exe scripts/reconstruct.py --input data/samples/01_HouseIndoor.jpg --output artifacts/moge2-houseindoor-001
.\.venv-moge2\Scripts\python.exe scripts/reconstruct.py --input data/samples/01_HouseIndoor.jpg --output artifacts/moge2-houseindoor-002
```

Dependencies were installed in `.venv-moge2` only, using the official cu128
index for torch/torchvision and the pinned inference requirements. No training
stack, other candidate checkpoint, mobile SDK or Unity project was installed.

## Actual measurements

| Measurement | Run 001 | Run 002 (repeat) |
| --- | ---: | ---: |
| Model loading / s | 0.615592 | 0.486388 |
| Preprocessing / s | 0.121196 | 0.098658 |
| Inference incl. tensor transfers / s | 0.645972 | 0.615643 |
| Geometry + map/mesh exports / s | 0.787999 | 0.783911 |
| Total reconstruction / s | 4.097205 | 2.550314 |
| Peak PyTorch GPU allocated / bytes | 1,191,056,384 | 1,191,056,384 |
| Peak PyTorch GPU reserved / bytes | 1,283,457,024 | 1,283,457,024 |
| Valid colored points | 390,952 | 390,952 |
| Filtered/rejected pixels | 2,264 | 2,264 |
| Mesh vertices | 97,334 | 97,334 |
| Mesh triangles | 189,916 | 189,916 |
| Point cloud bytes | 6,255,475 | 6,255,475 |
| GLB bytes | 3,837,344 | 3,837,344 |

Downloads, Python/framework imports and final metadata/hash writing are excluded
from total; other setup overhead is included, so total exceeds named stages.
CUDA is synchronized for measured inference/loading. These are two process runs
with cache/initialization effects, not statistical latency/throughput estimates.
VRAM is the process allocator peak, not total nvidia-smi memory or a requirement
guarantee. No OOM occurred; retry behavior was tested with simulated exceptions.

## Verification and limitations

Depth, pointmap, validity mask, filtered mask and normals were exactly equal
between these two runs (maximum difference 0). Same-hardware/software evidence
does not establish cross-platform bitwise reproducibility. Saved PLY/GLB load
successfully with expected counts and finite vertices. Maximum camera
reprojection error is 0.000142494 pixels. This verifies coordinate/export
consistency, not reconstruction accuracy against the real room.

Predicted Z depth spans 0.893908–4.743814 model-estimated meters. No reference
measurement exists, so scale accuracy and absolute room dimension error are
unknown. Raw arrays/PLY use OpenCV camera coordinates; GLB uses glTF axes with
diag(1,-1,-1), no recentering or rescaling. Metric arrays are never replaced by
normalized preview values. No hidden surface completion is used.

The subsequent experimental RANSAC run used an explicitly unverified upright
camera assumption and found 2 wall plane candidates, no accepted floor/ceiling
plane and no complete room bounds. Furniture and nonplanar predictions limit
segmentation. `room.json` remains partial with all room dimensions null. Plane
envelopes/intersections are labeled inferred; no such envelopes are added to the
observed mesh. Final estimator provenance and bundle hashes are in the handoff.

The clean-source final room estimator commit is
`3a3e5fdfb17b0f9c9151d48556d9b07fac952d42`; its measured stage took 0.044955 s.
At that same commit run 003 used --target-faces 20000 and produced 19,999
triangles / 10,636 vertices / a 411,180-byte GLB. Checkpoint verification took
0.116973 s, preprocessing 0.100441 s, loading 0.713000 s, inference 0.651468 s,
geometry/exports 0.894141 s, total 3.024352 s. Allocator peaks and raw predicted
arrays match runs 001/002. Simplified boundaries differ and no geometric-error
benchmark was measured for this LOD. All raw measurements are tracked in the
adjacent moge2-houseindoor-001/ folder.

## Artifact locations and next step

All binary artifacts remain local and ignored under
`artifacts/moge2-houseindoor-001/` and `002/`. Small measured metrics, metadata,
verification and transfer index may be versioned. They are not evidence of an
external upload. The prepared local viewer bundle carries a SHA-256 index for
explicit private transfer to macOS. Next: additional overlapping room views,
orientation evidence and a measured reference; validate a Unity importer's
axes/units on macOS before integration. No additional model or mobile deployment
is part of this task.
