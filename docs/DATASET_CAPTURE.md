# Real room collection and evaluation

Owner photographs can be collected later; the laboratory already works with
licensed official indoor examples recorded by the existing case registry. Those
pilot scenes are not a representative accuracy benchmark and have no ground truth.

1. Capture one unchanged room per scene. Walk between viewpoints with substantial
   shared textured surfaces; include corners/floor/walls from several positions.
   Avoid pure rotations, moving objects, blur and extreme lighting changes.
2. Preserve original photographs/EXIF and ordering. Start with two overlapping
   images; add 4/8/16/32 only when available, then measure memory for that profile.
   Do not duplicate/crop one image and label it multi-view.
3. Upload or copy into ignored `data/<capture-id>/`; create a named dataset/scene,
   reorder the first subsets and explicitly confirm same scene. Save a revision.
   Record camera/lens settings, capture date, camera intrinsics if calibrated,
   orientation/gravity evidence and physical measurement method/uncertainty.
4. Keep room imagery, addresses and reference scans private. Transfer through an
   agreed private artifact channel, record hashes and verify on the other machine.
   Git shares manifests/sanitized summaries, not photographs, weights or scans.
5. An attached reference alone is not ground truth. Verify coordinates, units,
   scale, overlap, pixel alignment and evaluation domain first. Do not mark a
   predicted surface or another model's output as measured truth.

## Optional executed accuracy protocols

Set scene `references` metadata explicitly. Geometry supports PLY, Nx3 NPY or
NPZ with `points` array. Fields: `geometry_path`, `reference_units: "meter"`,
`alignment_verified: true`, a finite proper positive uniform-similarity
`prediction_to_reference` 4x4 matrix and `distance_threshold_m` (default .05).
The evaluator does not fit ICP/scale automatically. It deterministically samples
at most 100,000 points per cloud (seed42), reports mean unsquared bidirectional
nearest-neighbor distance divided by two, threshold precision/recall/F-score.
Report this sampling and threshold when comparing results.

Depth requires `depth_path` to a meter NPY with identical canonical pixels,
`depth_alignment_verified: true`, and positive `depth_scale_to_m` converting the
prediction. No silent resize, crop matching or scale calibration is applied.
Valid positive finite pixels yield RMSE and AbsRel. Choose only a single input
view for this first-view reference protocol. Relative DA3 predictions need an
independently justified scale. Attachments of metadata JSON can be recorded as
`protocol_attachment`; they are not parsed as aligned geometry automatically.

Room layout IoU/dimension MAE/relative dimension error stay N/A: current outputs
are partial observations and do not define a closed calibrated room. Unseen
walls, floor, ceiling and missing dimensions must remain unknown. Measurements
are metadata until a documented parametric evaluation is implemented.
