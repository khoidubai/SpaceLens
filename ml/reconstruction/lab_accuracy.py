"""Optional explicitly aligned reference evaluation. No calibration is inferred."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree


def evaluate(points, views, references, root):
    result = {key: None for key in ['depth_rmse_m', 'absolute_relative_error', 'chamfer_mean_distance_m', 'precision', 'recall', 'f_score', 'room_layout_iou', 'room_dimension_mae_m', 'relative_dimension_error']}
    result.update(evaluated=False, reason='No suitable verified reference/alignment protocol', alignment_protocol=references)
    if not references: return result
    if references.get('geometry_path') and references.get('alignment_verified') is True and references.get('reference_units') == 'meter':
        import open3d as o3d
        transform = np.asarray(references.get('prediction_to_reference'), dtype=np.float64)
        if transform.shape != (4, 4) or not np.isfinite(transform).all() or not np.allclose(transform[3], [0, 0, 0, 1]): raise ValueError('Reference alignment needs a finite 4x4 similarity transform')
        singular = np.linalg.svd(transform[:3, :3], compute_uv=False)
        if not np.allclose(singular, singular[0], rtol=1e-4) or singular[0] <= 0 or np.linalg.det(transform[:3, :3]) <= 0: raise ValueError('Alignment must be proper rotation, positive uniform scale and translation')
        path = Path(root) / references['geometry_path']
        if path.suffix == '.npy':
            reference = np.load(path, allow_pickle=False)
        elif path.suffix == '.npz':
            with np.load(path, allow_pickle=False) as archive: reference = archive['points']
        else:
            reference = np.asarray(o3d.io.read_point_cloud(str(path)).points)
        if reference.ndim != 2 or reference.shape[1] != 3: raise ValueError('Reference geometry requires Nx3 points')
        if not len(reference) or not np.isfinite(reference).all(): raise ValueError('Reference cloud empty or nonfinite')
        prediction = points @ transform[:3, :3].T + transform[:3, 3]
        rng = np.random.default_rng(42)
        if len(reference) > 100000: reference = reference[rng.choice(len(reference), 100000, replace=False)]
        if len(prediction) > 100000: prediction = prediction[rng.choice(len(prediction), 100000, replace=False)]
        distance = cKDTree(reference).query(prediction)[0]; reverse = cKDTree(prediction).query(reference)[0]
        threshold = float(references.get('distance_threshold_m', .05))
        if not 0 < threshold <= 10: raise ValueError('Invalid accuracy distance threshold')
        precision, recall = float((distance <= threshold).mean()), float((reverse <= threshold).mean())
        result.update(evaluated=True, reason='Evaluated using explicitly user-verified similarity alignment; no automatic ICP/scale fitting',
                      chamfer_mean_distance_m=float((distance.mean() + reverse.mean()) / 2), precision=precision, recall=recall,
                      f_score=2 * precision * recall / (precision + recall) if precision + recall else 0,
                      sampling='deterministic seed 42, maximum 100000 points per cloud', distance_threshold_m=threshold,
                      chamfer_definition='mean bidirectional unsquared Euclidean nearest-neighbor distance, divided by 2')
    if references.get('depth_path') and references.get('depth_alignment_verified') is True:
        target = np.load(Path(root) / references['depth_path'], allow_pickle=False)
        scale = float(references.get('depth_scale_to_m', 1))
        if not np.isfinite(scale) or scale <= 0: raise ValueError('Depth scale must be finite and positive')
        prediction = views[0]['depth'] * scale
        if target.shape != prediction.shape: raise ValueError('Depth accuracy requires identical pixels/resolution; no silent reference resizing')
        valid = np.isfinite(target) & (target > 0) & np.isfinite(prediction) & (prediction > 0)
        if not valid.any(): raise ValueError('No valid matched depth reference pixels')
        delta = prediction[valid] - target[valid]
        result.update(evaluated=True, depth_rmse_m=float(np.sqrt(np.mean(delta ** 2))), absolute_relative_error=float(np.mean(np.abs(delta) / target[valid])), reason='Explicit matched-pixel depth protocol supplied by dataset owner')
    result['room_accuracy_reason'] = 'No reconstructed closed calibrated room/layout; dimensions remain unknown'
    return result
