"""Experimental plane candidates from visible geometry, never room completion."""
from itertools import combinations

import numpy as np
from scipy.spatial import ConvexHull, QhullError, cKDTree


def reference_scale(point_a, point_b, measured_distance_m):
    """Diagnostic scale factor; caller must apply it consistently to all exports."""
    point_a, point_b = np.asarray(point_a), np.asarray(point_b)
    if point_a.shape != (3,) or point_b.shape != (3,):
        raise ValueError("Reference endpoints must be 3-vectors")
    distance = np.linalg.norm(point_a - point_b)
    if not np.isfinite(distance) or distance <= 1e-8 or not np.isfinite(measured_distance_m) or measured_distance_m <= 0:
        raise ValueError("Reference needs two distinct finite points and positive measured distance")
    return float(measured_distance_m / distance)


def camera_height_scale(plane, measured_camera_height_m):
    normal = np.asarray(plane[:3], dtype=np.float64)
    offset = float(plane[3])
    norm = np.linalg.norm(normal)
    if not np.isfinite(norm) or norm <= 1e-8:
        raise ValueError("Floor plane normal is invalid")
    distance = abs(offset) / norm
    if not np.isfinite(distance) or distance <= 1e-8 or not np.isfinite(measured_camera_height_m) or measured_camera_height_m <= 0:
        raise ValueError("A verified floor plane and positive camera height are required")
    return float(measured_camera_height_m / distance)


def fit_planes(points, seed=42, max_planes=6, threshold_m=0.03,
               max_points=8000, iterations=180, min_support=0.06):
    points = np.asarray(points, dtype=np.float64)
    if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
        raise ValueError("Plane fitting requires finite Nx3 points")
    if threshold_m <= 0 or max_points < 3 or iterations < 1 or not 0 < min_support <= 1:
        raise ValueError("Invalid RANSAC parameters")
    rng = np.random.default_rng(seed)
    if len(points) > max_points:
        points = points[rng.choice(len(points), max_points, replace=False)]
    remaining = points.copy()
    minimum = max(30, int(min_support * len(points)))
    planes = []
    for _ in range(max_planes):
        if len(remaining) < minimum:
            break
        triples = remaining[rng.integers(len(remaining), size=(iterations, 3))]
        normals = np.cross(triples[:, 1] - triples[:, 0], triples[:, 2] - triples[:, 0])
        length = np.linalg.norm(normals, axis=1)
        nondegenerate = length > 1e-8
        normals = normals[nondegenerate] / length[nondegenerate, None]
        if not len(normals):
            break
        offsets = -np.einsum("ij,ij->i", normals, triples[nondegenerate, 0])
        distances = np.abs(remaining @ normals.T + offsets)
        counts = (distances < threshold_m).sum(axis=0)
        best = int(counts.argmax())
        support = distances[:, best] < threshold_m
        if support.sum() < minimum:
            break
        cluster = remaining[support]
        center = cluster.mean(axis=0)
        _, _, vectors = np.linalg.svd(cluster - center, full_matrices=False)
        normal = vectors[-1]
        if normal[np.abs(normal).argmax()] < 0:
            normal = -normal
        offset = -float(normal @ center)
        refined_support = np.abs(remaining @ normal + offset) < threshold_m
        cluster = remaining[refined_support]
        residual = np.abs(cluster @ normal + offset)
        planes.append({"normal": normal, "offset": offset, "points": cluster,
                       "sampled_support": len(cluster), "residual_median_m": float(np.median(residual))})
        remaining = remaining[~refined_support]
    return planes


def support_envelope(plane):
    """Convex support envelope is explicitly inferred, never observed fill."""
    points, normal = plane["points"], plane["normal"]
    origin = points.mean(axis=0)
    origin = origin - (normal @ origin + plane["offset"]) * normal
    axis = np.eye(3)[np.abs(normal).argmin()]
    axis = np.cross(normal, axis)
    axis /= np.linalg.norm(axis)
    other = np.cross(normal, axis)
    local = np.column_stack([(points - origin) @ axis, (points - origin) @ other])
    hull = ConvexHull(local)
    # Project onto fitted plane; do not mislabel noisy sample extrema as corners.
    coordinates = local[hull.vertices]
    return origin + coordinates[:, :1] * axis + coordinates[:, 1:] * other


def estimate_room(points, seed=42, up=None, up_source=None, threshold_m=0.03):
    planes = fit_planes(points, seed=seed, threshold_m=threshold_m)
    if up is not None:
        up = np.asarray(up, dtype=np.float64)
        if up.shape != (3,) or not np.isfinite(up).all() or np.linalg.norm(up) < 1e-8:
            raise ValueError("Up vector must be a finite nonzero 3-vector")
        up = up / np.linalg.norm(up)
    surfaces = {"floor": [], "walls": [], "ceiling": [], "unclassified": []}
    for index, plane in enumerate(planes):
        normal = plane["normal"]
        center = plane["points"].mean(axis=0)
        kind = "unclassified"
        if up is not None:
            alignment = abs(float(normal @ up))
            if alignment > np.cos(np.deg2rad(15)):
                elevation = float(center @ up)
                if elevation < -0.15:
                    kind = "floor"
                elif elevation > 0.15:
                    kind = "ceiling"
            elif alignment < np.sin(np.deg2rad(15)):
                kind = "walls"
        try:
            envelope = support_envelope(plane).tolist()
        except (ValueError, QhullError):
            envelope = []
        surfaces[kind].append({"id": f"plane-{index:03d}",
                               "classification": kind + "_geometric_candidate",
                               "plane_equation": [*normal.tolist(), plane["offset"]],
                               "support": "visible_model_predicted_points_not_sensor_measurements",
                               "sampled_inlier_count": plane["sampled_support"],
                               "median_residual_m": plane["residual_median_m"],
                               "support_bounds_m": [plane["points"].min(axis=0).tolist(), plane["points"].max(axis=0).tolist()],
                               "envelope_vertices_m": envelope,
                               "envelope_is_inferred": True,
                               "envelope_warning": "Convex envelope may span occlusion/holes; not measured surface fill",
                               "semantic_label_verified": False})
    corners, separations = [], []
    trees = [cKDTree(plane["points"]) for plane in planes]
    for ids in combinations(range(len(planes)), 3):
        matrix = np.stack([planes[index]["normal"] for index in ids])
        if abs(np.linalg.det(matrix)) < 0.15:
            continue
        offsets = np.array([planes[index]["offset"] for index in ids])
        intersection = np.linalg.solve(matrix, -offsets)
        if all(trees[index].query(intersection)[0] < 0.3 for index in ids):
            corners.append({"position_m": intersection.tolist(),
                            "planes": [f"plane-{index:03d}" for index in ids],
                            "evidence": "inferred_plane_intersection_not_verified_room_corner"})
    for i, j in combinations(range(len(planes)), 2):
        dot = float(planes[i]["normal"] @ planes[j]["normal"])
        if abs(dot) > .99:
            distance = abs(planes[i]["offset"] - np.sign(dot) * planes[j]["offset"])
            separations.append({"planes": [f"plane-{i:03d}", f"plane-{j:03d}"],
                                "distance_m": distance,
                                "validity": "parallel_plane_separation_not_verified_room_dimension"})
    return {"schema_version": "1.0.0", "units": "meter",
            "coordinate_system": {"frame": "opencv_camera_right_handed", "x": "right", "y": "down", "z": "forward", "origin": "source_camera"},
            "estimated_room_dimensions_m": {"width": None, "depth": None, "height": None},
            "surfaces": surfaces, "corner_candidates": corners,
            "parallel_plane_separations": separations,
            "calibration": {"method": "none", "scale_source": "learned_metric_prior_uncalibrated",
                            "scale_factor_applied": 1.0, "metric_accuracy_verified": False},
            "estimation": {"status": "partial" if planes else "invalid", "complete_room_valid": False,
                           "room_dimensions_valid": False, "ransac_threshold_m": threshold_m,
                           "seed": seed, "observed_surface_source": "geometry_mask.npy + pointmap.npy",
                           "manhattan_world_enforced": False,
                           "up_vector": None if up is None else up.tolist(),
                           "up_source": up_source or "unknown_no_semantic_classification"},
            "limitations": ["Single view does not establish complete room extent or topology",
                            "Geometric plane labels can include furniture or other planar objects",
                            "Estimated up vector/camera roll or pitch affects floor/wall labels",
                            "No hidden surfaces are synthesized; support envelopes and intersections are inferred",
                            "No reference measurement, verified floor or metric ground truth supplied"],
            "next_required_evidence": ["Additional overlapping views covering occluded walls and corners",
                                      "Gravity/camera orientation or confirmed upright pose",
                                      "Measured reference distance or camera height with verified floor plane"]}
