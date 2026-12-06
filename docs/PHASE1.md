# Phase 1 baseline: RGB photograph to visible geometry

Implemented scope: interchangeable pretrained MoGe-2 adapter, validity/outlier
filtering, conservative grid mesh, optional quadric simplification, colored PLY,
glTF GLB, metric depth and explicit camera/provenance/performance records.
This does not close the room, fill occlusions, train models, or deploy a mobile
app. The official model returns estimates; no measured scale accuracy is claimed.

## Windows setup

Requires Git, CPython 3.12 and a supported NVIDIA driver. Tested hardware and
commands are in `research/experiments/ENVIRONMENT_WINDOWS_2026-12-06.md`.
Keep `.venv-tools` for infrastructure; create a separate inference environment:

```powershell
python -m venv .venv-moge2
.\.venv-moge2\Scripts\python.exe -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cu128
.\.venv-moge2\Scripts\python.exe -m pip install -r environments/windows/moge2/requirements.lock
.\.venv-moge2\Scripts\python.exe -m pip check
python scripts/prepare_moge2.py
.\.venv-moge2\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-moge2\Scripts\python.exe scripts/reconstruct.py --input data/samples/01_HouseIndoor.jpg --output artifacts/moge2-houseindoor-001
```

The lock records all installed packages, including utils3d's transitive
matplotlib/ModernGL dependencies. `requirements.in` documents the manually
selected runtime subset; no MoGe training/UI dependency bundle is installed.
MoGe itself is imported only from the source revision in `configs/moge2.json`,
not moving upstream main. The pinned source is downloaded into ignored `.cache/`.
The prepare script validates the official Hugging Face LFS SHA-256 and creates
manifests. It preserves existing payloads and errors on mismatched source/data.

No toolkit, driver, global Python packages, Gradio, Unity or Open3D installation
is performed. The NVIDIA driver CUDA capability is distinct from the wheel's
CUDA 12.8 runtime. Do not install MoGe-3 dependencies to run this adapter.

## Experimental partial room structure

After a baseline succeeds:

```powershell
.\.venv-moge2\Scripts\python.exe scripts/estimate_room.py --reconstruction artifacts/moge2-houseindoor-001 --assume-upright
.\.venv-moge2\Scripts\python.exe scripts/verify_reconstruction.py --reconstruction artifacts/moge2-houseindoor-001 --repeat artifacts/moge2-houseindoor-002
.\.venv-moge2\Scripts\python.exe scripts/preview_reconstruction.py --reconstruction artifacts/moge2-houseindoor-001
```

Without `--assume-upright` or a supplied `--up x y z`, planes remain unclassified.
The example assumption is explicitly unverified, not IMU-derived gravity.
Deterministic RANSAC samples at most 8,000 valid points and extracts up to six
planes with a 0.03 m inlier threshold. PCA refines consensus planes. This method
does not segment semantics; planar furniture can be a false wall/floor candidate.
Normals within 15 degrees of up suggest horizontal candidates; normals near
perpendicular suggest walls. Camera-relative elevation distinguishes floor vs
ceiling candidates only under the stated up assumption. Manhattan orthogonality
is inspected through plane orientations but never forced onto the measured map.

`room.json` is validated against `packages/contracts/room.schema.json` version
1.0.0. It contains units/axes, plane equations, support bounds, explicitly inferred
convex envelopes/intersections, calibration state and limitations. Envelopes can
span holes/occlusion; they are not extra measured mesh surfaces. Width/depth/height
remain null because single-view coverage cannot establish complete room bounds.
Candidate plane separations are not automatically promoted to room dimensions.

Two scale diagnostic functions are provided and tested: reference distance
`s = measured_distance / predicted_distance`, and verified floor/camera-height
`s = measured_camera_height / distance(camera, floor_plane)`. No reference or
verified floor is supplied for this photo, so neither is applied. Original
model scale is preserved with factor 1.0. Future calibration must create a new
derived run, scale point/depth/planes/camera transforms consistently and retain
the original arrays; never silently replace the baseline scale.

The executed sample found only two wall candidates and no accepted floor/ceiling
planes at these parameters. It correctly returns partial geometry, requests more
views/gravity/reference evidence and makes no complete room or dimension claim.

## Input and resource controls

JPEG and PNG photographs are supported. EXIF orientation is applied and images
are converted to RGB, preserving aspect ratio. Default max side is 768 pixels,
token resolution level is 2, seed is 42 and mesh stride is 2. The checkpoint's
effective token count and OOM retry attempts are captured in metadata.

CLI overrides: `--max-side 512`, `--resolution-level 0`, `--mesh-stride 1`,
`--target-faces 20000`, `--checkpoint`, `--moge-source`, `--device`.
On a recognized inference CUDA OOM, retry at level 0, clear unused allocator
cache, then report a typed failure if still unsuccessful. Model-load OOM reports
that an official smaller checkpoint is needed; it does not switch models or
silently use CPU. Lowering image max side is the next explicit diagnostic step.
Synthetic OOM tests prove control flow, not a real memory-exhaustion benchmark.

Use a unique output directory per run. Existing nonempty outputs are never
overwritten. On failure inspect partial outputs, then resume into another run ID.
Inference is local-only: missing weights cause an error, not an unexpected fetch.

## Output contract

| File | Meaning |
| --- | --- |
| input.jpg | Resized/oriented JPEG preview; lossy, not canonical inference pixels |
| input_original.jpg/png | Original file copied for traceability; original hash recorded |
| input_rgb.png | Lossless canonical RGB input actually passed to the adapter |
| depth.npy | Float32 camera Z depth in model-estimated meters; invalid values NaN |
| depth_preview.png | Grayscale depth display; invalid black; contrast is not metric |
| pointmap.npy | Camera-space float32 points; original predicted scale preserved |
| validity_mask.npy | Model mask intersected with finite positive geometry |
| geometry_mask.npy | Further statistical outlier filtering used for exports |
| normals.npy | Optional original camera-space normals |
| pointcloud.ply | Colored valid points, OpenCV camera coordinates, meters |
| scene.glb | Observed-surface colored mesh, glTF camera-local coordinates, meters |
| camera.json | Versioned axes, intrinsics, transforms and scale qualification |
| metrics.json | Measured stage timings, allocator peaks, counts/bytes and software |
| reconstruction_metadata.json | Source/checkpoint/input hashes, configuration and scope |

Timings use a monotonic clock and CUDA synchronization. Inference includes tensor
transfer and CPU output transfer; loading excludes Python import overhead, while
total covers setup after framework imports through geometry exports. Artifact
hashing/metadata finalization and dependency downloads are excluded from total.
PyTorch allocated/reserved peaks are process-local, not whole-system VRAM. Cold
first-run initialization may dominate; one run is not a performance benchmark.

## Coordinates and Unity integration

Raw arrays and PLY: right-handed OpenCV camera frame, X right, Y down, Z forward;
depth is Z, not Euclidean ray distance. Normalized intrinsics use pixel centers
`(u+0.5)/W, (v+0.5)/H`. Pixel intrinsics subtract 0.5 from scaled principal points.
The local origin is the source camera, with no globally localized world pose.

GLB uses right-handed glTF X right, Y up, Z backward. Vertices are transformed
by diag(1,-1,-1); no rescaling or centering is performed. Unity uses a different
handedness; an importer may apply its own transform. macOS must verify the chosen
importer's axes, winding and meter scale rather than apply a second conversion.
For raw OpenCV points directly to conventional Unity camera coordinates the
reflection is diag(1,-1,1); winding/normals need corresponding handling.

The mesh is a partial view surface, not a navigable watertight room. Depth jumps
and invalid pixels block triangles across every coarse grid cell, including
interior pixels at larger strides. Statistical filtering and decimation are
configurable; quadric simplification approximates observed surfaces and can
change boundaries. Keep the unsimplified mesh for quantitative comparisons.

## macOS handoff

Fetch the Phase 1 branch/commit and read root memory/handoff records first.
The Windows CUDA lock is not a macOS inference environment. For geometry-only
tests, create a separate Python 3.12 environment and install
`environments/requirements-geometry.lock`; run the same unittest command. These
cross-platform CI jobs need an actual remote run before claiming macOS support.
Obtain GLB/camera/room metadata from a verified artifact transfer or regenerate
the official sample on Windows. Git deliberately does not contain binary outputs.
Do not copy Windows virtualenvs, sign apps or implement the Unity viewer in this task.

Prepare a compact local viewer bundle after verification:

```powershell
python scripts/package_viewer_handoff.py --reconstruction artifacts/moge2-houseindoor-001 --output artifacts/spacelens-phase1-viewer.zip
```

This includes the GLB and small input/metadata files, with internal SHA-256 index
and CRC/hash roundtrip verification; no weights are included. It is a local ZIP,
not an uploaded artifact. Transfer it using the agreed private channel, verify
the archive SHA-256 against its manifest, then check the internal file hashes.
An external artifact store remains a separate pending task.
