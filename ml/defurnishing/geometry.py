"""Evidence-supported plane completion; hidden pixels are explicit hypotheses."""
import cv2
import numpy as np
import trimesh
from PIL import Image


def world_points(view):
    p, matrix = view['points'], view['pose']
    return p @ matrix[:3, :3].T + matrix[:3, 3]


def project(points, view):
    inverse = np.linalg.inv(view['pose'])
    camera = points @ inverse[:3, :3].T + inverse[:3, 3]
    k = view['intrinsics']
    z = camera[..., 2]
    with np.errstate(divide='ignore', invalid='ignore'):
        x = np.rint(k[0, 0] * camera[..., 0] / z + k[0, 2])
        y = np.rint(k[1, 1] * camera[..., 1] / z + k[1, 2])
    h, w = view['depth'].shape
    valid = np.isfinite(x) & np.isfinite(y) & (z > 0) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
    return np.nan_to_num(x).clip(0, w - 1).astype(int), np.nan_to_num(y).clip(0, h - 1).astype(int), z, valid


def reconcile_masks(views):
    """Propagate removal labels only onto the same depth-visible predicted surface."""
    original = [v['mask'].copy() for v in views]
    for index, view in enumerate(views):
        points = world_points(view)
        mask = original[index].copy()
        for other_index, other in enumerate(views):
            if index == other_index:
                continue
            x, y, z, visible = project(points, other)
            visible &= other['valid'][y, x] & (np.abs(other['depth'][y, x] - z) < .03 + .03 * np.maximum(z, 0))
            mask |= visible & original[other_index][y, x]
        view['mask'] = mask & ~view['protected']


def fit_planes(views, labels, profile):
    rng = np.random.default_rng(profile['seed'])
    planes = []
    world = [world_points(v) for v in views]
    for category in ('wall', 'floor', 'ceiling'):
        ids = [int(i) for i, name in labels.items() if name.lower() == category]
        support = [p[v['valid'] & ~v['mask'] & np.isin(v['semantic'], ids) & (v['semantic_confidence'] > .55)]
                   for p, v in zip(world, views)]
        points = np.concatenate(support)
        if len(points) > 6000:
            points = points[rng.choice(len(points), 6000, replace=False)]
        for _ in range(profile['max_planes_per_category']):
            if len(points) < profile['plane_min_support']:
                break
            best = np.zeros(len(points), dtype=bool)
            for _ in range(160):
                a, b, c = points[rng.choice(len(points), 3, replace=False)]
                normal = np.cross(b - a, c - a)
                length = np.linalg.norm(normal)
                if length < 1e-8:
                    continue
                normal /= length
                inliers = np.abs((points - a) @ normal) < profile['plane_threshold']
                if inliers.sum() > best.sum():
                    best = inliers
            if best.sum() < profile['plane_min_support']:
                break
            selected = points[best]
            center = np.median(selected, axis=0)
            _, _, basis = np.linalg.svd(selected - center, full_matrices=False)
            normal = basis[-1]
            uv = (selected - center) @ basis[:2].T
            bounds = np.array([np.quantile(uv, .01, axis=0), np.quantile(uv, .99, axis=0)])
            margin = np.maximum(.1, (bounds[1] - bounds[0]) * .25)
            planes.append({'id': len(planes) + 1, 'category': category,
                'center': center.tolist(), 'normal': normal.tolist(), 'basis': basis[:2].tolist(),
                'bounds': (bounds + np.array([-margin, margin])).tolist(),
                'sample_support': int(best.sum()),
                'median_residual': float(np.median(np.abs((selected - center) @ normal))),
                'support': 'model-predicted visible semantic geometry; unverified',
                'extension': 'inferred bounded plane; bounds expanded25% from sampled support'})
            points = points[~best]
    return planes


def complete_view(view, planes):
    h, w = view['depth'].shape
    yy, xx = np.mgrid[:h, :w]
    k, pose = view['intrinsics'], view['pose']
    rays = np.stack([(xx - k[0, 2]) / k[0, 0], (yy - k[1, 2]) / k[1, 1], np.ones((h, w))], axis=-1)
    directions = rays @ pose[:3, :3].T
    origin = pose[:3, 3]
    nearest = np.full((h, w), np.inf)
    surface = np.zeros((h, w), np.uint8)
    # Only the nearest compatible plane behind removed foreground is used.
    for plane in planes:
        normal, center = np.array(plane['normal']), np.array(plane['center'])
        denominator = directions @ normal
        distance = np.divide((center - origin) @ normal, denominator,
            out=np.full_like(denominator, np.inf), where=np.abs(denominator) > 1e-6)
        with np.errstate(invalid='ignore'):
            p = origin + directions * distance[..., None]
            uv = (p - center) @ np.array(plane['basis']).T
        bounds = np.array(plane['bounds'])
        inside = np.all((uv >= bounds[0]) & (uv <= bounds[1]), axis=-1)
        candidate = inside & np.isfinite(distance) & (distance > .05) & (distance < 50)
        # Never complete in front of measured/predicted furniture support.
        candidate &= ~view['valid'] | (distance >= view['depth'] - .03)
        take = candidate & (distance < nearest)
        nearest[take], surface[take] = distance[take], plane['id']
    inferred = view['mask'] & np.isfinite(nearest)
    depth = view['depth'].copy()
    depth[inferred] = nearest[inferred]
    valid = (view['valid'] & ~view['mask']) | inferred
    points = view['points'].copy()
    points[inferred] = (rays * depth[..., None])[inferred]
    # IDs come from completed architecture only, not RGB furniture contours.
    guide = cv2.Canny((surface.astype(np.uint16) * 17).clip(0, 255).astype(np.uint8), 5, 15)
    view.update(clean_depth=depth, clean_points=points, clean_valid=valid,
                inferred=inferred, plane_ids=surface, edges=guide)
    return {'removed_pixels': int(view['mask'].sum()), 'inferred_pixels': int(inferred.sum()),
            'unresolved_removed_pixels': int((view['mask'] & ~inferred).sum()),
            'preserved_predicted_pixels': int((view['valid'] & ~view['mask']).sum())}


def share_texture(views):
    """Reproject already generated background only where completed depths agree."""
    for index, view in enumerate(views):
        matrix = view['pose']
        points = view['clean_points'] @ matrix[:3, :3].T + matrix[:3, 3]
        shared = np.zeros_like(view['mask'])
        for anchor in views[:index]:
            x, y, z, visible = project(points, anchor)
            visible &= anchor['clean_valid'][y, x] & (np.abs(anchor['clean_depth'][y, x] - z) < .03 + .02 * np.maximum(z, 0))
            take = visible & view['inferred'] & ~shared
            view['clean_rgb'][take] = anchor['clean_rgb'][y[take], x[take]]
            shared |= take
        view['reprojected_texture_pixels'] = int(shared.sum())


def export_scene(views, output, stride):
    from ml.reconstruction.geometry import mesh_from_grid, GeometryConfig, CV_TO_GLTF
    scene = trimesh.Scene()
    clouds, colors = [], []
    counts = {'triangles': 0, 'inferred_triangles': 0, 'vertices': 0}
    for index, view in enumerate(views):
        image = Image.fromarray(view['clean_rgb'])
        for source, valid in [('preserved', view['clean_valid'] & ~view['inferred']),
                              ('inferred', view['inferred'])]:
            try:
                mesh = mesh_from_grid(view['clean_points'], view['clean_depth'], valid,
                                      view['clean_rgb'], GeometryConfig(stride=stride))
            except ValueError as error:
                if 'No continuous valid triangles' in str(error):
                    continue
                raise
            p = mesh.vertices
            k = view['intrinsics']
            h, w = view['depth'].shape
            uv = np.stack([(k[0, 0] * p[:, 0] / p[:, 2] + k[0, 2] + .5) / w,
                           1 - (k[1, 1] * p[:, 1] / p[:, 2] + k[1, 2] + .5) / h], axis=-1)
            material = trimesh.visual.material.PBRMaterial(baseColorTexture=image,
                metallicFactor=0, roughnessFactor=1, doubleSided=True)
            mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=material)
            mesh.apply_transform(view['pose'])
            mesh.apply_transform(CV_TO_GLTF)
            mesh.metadata = {'provenance': source, 'view': index, 'calibrated': False}
            scene.add_geometry(mesh, node_name=f'view{index}_{source}', geom_name=f'view{index}_{source}')
            counts['triangles'] += len(mesh.faces)
            counts['vertices'] += len(mesh.vertices)
            if source == 'inferred':
                counts['inferred_triangles'] += len(mesh.faces)
        p = view['clean_points'][view['clean_valid']]
        p = p @ view['pose'][:3, :3].T + view['pose'][:3, 3]
        clouds.append(p)
        colors.append(view['clean_rgb'][view['clean_valid']])
    if not counts['triangles']:
        raise ValueError('No supported empty-room mesh can be exported')
    scene.export(output / 'empty.glb')
    trimesh.points.PointCloud(np.concatenate(clouds), colors=np.concatenate(colors)).export(output / 'empty.ply')
    return {**counts, 'point_count': sum(map(len, clouds)), 'glb_bytes': (output / 'empty.glb').stat().st_size,
            'ply_bytes': (output / 'empty.ply').stat().st_size}
