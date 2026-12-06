"""Conservative configurable refinement of real maps. Raw observations stay immutable."""
from pathlib import Path
import time
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import trimesh

from .geometry import CV_TO_GLTF, GeometryConfig, mesh_from_grid
from .room import estimate_room, fit_planes
from services.api.lab.common import ROOT, read, write


DEFAULTS = {'statistical_neighbors': 0, 'statistical_std': 2., 'radius': 0., 'radius_neighbors': 3,
            'voxel': 0., 'consistency_tolerance': 0., 'min_component_faces': 0,
            'mesh_stride': 2, 'depth_jump': .04, 'target_faces': 20000, 'normals': False,
            'tsdf': False, 'tsdf_voxel': .03, 'tsdf_truncation': .12}


def validate_geometry(config):
    if set(config) - set(DEFAULTS):
        raise ValueError('Unknown geometry option')
    cfg = {**DEFAULTS, **config}
    if not 1 <= cfg['mesh_stride'] <= 16 or not 0 < cfg['depth_jump'] <= 1:
        raise ValueError('Invalid mesh stride/depth jump')
    if not 0 <= cfg['voxel'] <= 1 or not 0 <= cfg['radius'] <= 2 or not 0 <= cfg['consistency_tolerance'] <= 2:
        raise ValueError('Invalid voxel/radius/consistency model-unit threshold')
    if not 0 <= cfg['statistical_neighbors'] <= 100 or not 1 <= cfg['radius_neighbors'] <= 100 or not 0 < cfg['statistical_std'] <= 10:
        raise ValueError('Invalid outlier thresholds')
    if not 4 <= cfg['target_faces'] <= 2_000_000 or not 0 <= cfg['min_component_faces'] <= 100000:
        raise ValueError('Invalid mesh target/component threshold')
    if not .005 <= cfg['tsdf_voxel'] <= .5 or not cfg['tsdf_voxel'] * 2 <= cfg['tsdf_truncation'] <= 2:
        raise ValueError('Invalid TSDF support/truncation band')
    return cfg


def mesh_metrics(mesh):
    if not len(mesh.faces):
        return {'vertices': len(mesh.vertices), 'triangles': 0, 'boundary_edges': 0, 'components': 0, 'degenerate_faces': 0}
    _, counts = np.unique(mesh.edges_sorted, axis=0, return_counts=True)
    components = trimesh.graph.connected_components(mesh.face_adjacency, nodes=np.arange(len(mesh.faces)), min_len=1)
    return {'vertices': len(mesh.vertices), 'triangles': len(mesh.faces), 'boundary_edges': int((counts == 1).sum()),
            'components': len(components), 'degenerate_faces': int((mesh.area_faces < 1e-12).sum())}


def process(directory, spec, configuration, references=None):
    import open3d as o3d
    started = time.perf_counter(); directory = Path(directory)
    export_time = 0.0
    def export(call, *args, **kwargs):
        nonlocal export_time
        begin = time.perf_counter()
        result = call(*args, **kwargs)
        export_time += time.perf_counter() - begin
        return result
    cfg = validate_geometry(configuration.get('geometry', {}))
    views = [dict(np.load(path, allow_pickle=False)) for path in sorted(directory.glob('view-*.npz'))]
    if not views:
        raise ValueError('No actual model maps to process')
    gauge = np.linalg.inv(views[0]['pose'])
    world, raw_masks, masks, camera_records = [], [], [], []
    for i, view in enumerate(views):
        pose = gauge @ view['pose']; view['local_pose'] = pose
        point = view['points']
        if not np.allclose(pose[3], [0, 0, 0, 1], atol=1e-4) or not np.allclose(pose[:3, :3].T @ pose[:3, :3], np.eye(3), atol=1e-3) or np.linalg.det(pose[:3, :3]) <= 0:
            raise ValueError('Camera pose is not a proper rigid transform')
        if not np.isfinite(view['intrinsics']).all() or min(view['intrinsics'][0, 0], view['intrinsics'][1, 1]) <= 0:
            raise ValueError('Invalid predicted pixel intrinsics')
        valid = view['mask'].astype(bool) & np.isfinite(point).all(-1) & np.isfinite(view['depth']) & (view['depth'] > 0)
        raw_masks.append(valid.copy())
        if 'confidence' in view and configuration.get('confidence', 0):
            values = view['confidence'][valid]
            valid &= view['confidence'] >= np.quantile(values, configuration['confidence'])
        masks.append(valid)
        world.append(point @ pose[:3, :3].T + pose[:3, 3])
        camera_records.append({'view': i, 'camera_to_first': pose.tolist(), 'original_camera_to_world': view['pose'].tolist(),
                               'intrinsics_pixels': view['intrinsics'].tolist(), 'image_shape': list(view['depth'].shape)})
        export(Image.fromarray(view['rgb']).save, directory / f'rgb-{i:02d}.png')
        for key in ['depth', 'confidence']:
            if key in view:
                value = view[key]; finite = valid & np.isfinite(value)
                a, b = np.percentile(value[finite], [2, 98])
                preview = np.zeros((*value.shape, 3), np.uint8)
                grey = np.clip((value[finite] - a) / max(b - a, 1e-8), 0, 1)
                if key == 'depth': grey = 1 - grey
                preview[finite] = (grey[:, None] * 255).astype(np.uint8)
                export(Image.fromarray(preview).save, directory / f'{key}-{i:02d}.png')
    # Cross-view support uses only shared FOV pixels; occluded observations are
    # retained. Observations with no corroborating view are not invented/deleted.
    checked, agreed = 0, 0
    if cfg['consistency_tolerance'] > 0 and len(views) > 1:
        for i, view in enumerate(views):
            consistent, testable = np.zeros_like(masks[i]), np.zeros_like(masks[i])
            for j, other in enumerate(views):
                if i == j: continue
                inv = np.linalg.inv(other['local_pose'])
                p = world[i] @ inv[:3, :3].T + inv[:3, 3]
                uv = p @ other['intrinsics'].T
                with np.errstate(invalid='ignore', divide='ignore'):
                    xy = np.rint(uv[..., :2] / uv[..., 2:3])
                xy = np.nan_to_num(xy, nan=-1, posinf=-1, neginf=-1).astype(np.int64)
                h, w = other['depth'].shape; x = xy[..., 0]; y = xy[..., 1]
                in_frame = masks[i] & (p[..., 2] > 0) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
                yy, xx = np.clip(y, 0, h - 1), np.clip(x, 0, w - 1)
                supported = in_frame & masks[j][yy, xx]
                observed = other['depth'][yy, xx]
                # A point behind observed geometry may be occluded, not inconsistent.
                supported &= p[..., 2] <= observed + cfg['consistency_tolerance']
                testable |= supported
                consistent |= supported & (np.abs(p[..., 2] - observed) <= cfg['consistency_tolerance'])
            checked += int(testable.sum()); agreed += int((consistent & testable).sum())
            masks[i] &= ~testable | consistent
    clouds = np.concatenate([p[m] for p, m in zip(world, masks)])
    colors = np.concatenate([v['rgb'][m] for v, m in zip(views, masks)])
    if len(clouds) < 3: raise ValueError('No geometry after confidence/consistency filtering')
    cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(clouds))
    cloud.colors = o3d.utility.Vector3dVector(colors / 255.)
    if cfg['statistical_neighbors']:
        cloud, _ = cloud.remove_statistical_outlier(nb_neighbors=min(cfg['statistical_neighbors'], len(cloud.points) - 1), std_ratio=cfg['statistical_std'])
    if cfg['radius']:
        cloud, _ = cloud.remove_radius_outlier(nb_points=cfg['radius_neighbors'], radius=cfg['radius'])
    if len(cloud.points) < 3: raise ValueError('Outlier settings removed all observations')
    accepted_tree = cKDTree(np.asarray(cloud.points))
    for i in range(len(views)):
        mask = masks[i].copy(); mask[masks[i]] = accepted_tree.query(world[i][masks[i]], k=1)[0] < 1e-6
        masks[i] = mask
    if cfg['voxel']: cloud = cloud.voxel_down_sample(cfg['voxel'])
    if cfg['normals']: cloud.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=max(cfg['radius'], .1), max_nn=30))
    export(o3d.io.write_point_cloud, str(directory / 'refined.ply'), cloud)
    raw_points = np.concatenate([p[m] for p, m in zip(world, raw_masks)])
    raw_colors = np.concatenate([v['rgb'][m] for v, m in zip(views, raw_masks)])
    export(trimesh.points.PointCloud(raw_points, raw_colors).export, directory / 'raw.ply')
    meshes = {}
    for kind, selected in [('raw', raw_masks), ('refined', masks)]:
        pieces = []
        for view, mask in zip(views, selected):
            mesh = mesh_from_grid(view['points'], view['depth'], mask, view['rgb'], GeometryConfig(stride=cfg['mesh_stride'], relative_depth_jump=cfg['depth_jump'], absolute_depth_jump_m=0, target_faces=cfg['target_faces'] // len(views) if kind == 'refined' else None))
            mesh.apply_transform(view['local_pose']); pieces.append(mesh)
        mesh = trimesh.util.concatenate(pieces)
        if kind == 'refined' and cfg['min_component_faces']:
            groups = trimesh.graph.connected_components(mesh.face_adjacency, nodes=np.arange(len(mesh.faces)), min_len=cfg['min_component_faces'])
            if not groups: raise ValueError('Component threshold removed all mesh faces')
            mesh.update_faces(np.concatenate(groups)); mesh.remove_unreferenced_vertices()
        meshes[kind] = mesh_metrics(mesh)
        mesh.apply_transform(CV_TO_GLTF); export(mesh.export, directory / (kind + '.glb'))
    tsdf = {'status': 'not_requested'}
    if cfg['tsdf']:
        volume = o3d.pipelines.integration.ScalableTSDFVolume(voxel_length=cfg['tsdf_voxel'], sdf_trunc=cfg['tsdf_truncation'], color_type=o3d.pipelines.integration.TSDFVolumeColorType.RGB8)
        for view, valid in zip(views, masks):
            h, w = view['depth'].shape; k = view['intrinsics']
            depth = np.where(valid, view['depth'], 0).astype(np.float32)
            rgbd = o3d.geometry.RGBDImage.create_from_color_and_depth(o3d.geometry.Image(np.ascontiguousarray(view['rgb'])), o3d.geometry.Image(depth), depth_scale=1., depth_trunc=float(depth.max() + 1), convert_rgb_to_intensity=False)
            volume.integrate(rgbd, o3d.camera.PinholeCameraIntrinsic(w, h, k[0, 0], k[1, 1], k[0, 2], k[1, 2]), np.linalg.inv(view['local_pose']))
        surface = volume.extract_triangle_mesh(); surface.compute_vertex_normals()
        mesh = trimesh.Trimesh(np.asarray(surface.vertices), np.asarray(surface.triangles), vertex_colors=np.asarray(surface.vertex_colors), process=False)
        if not len(mesh.faces): raise ValueError('TSDF has no observed zero-crossing surface at these settings')
        tsdf = {'status': 'completed', **mesh_metrics(mesh), 'units': spec['scale'], 'observed_support_band': cfg['tsdf_truncation']}
        mesh.apply_transform(CV_TO_GLTF); export(mesh.export, directory / 'tsdf.glb')
    # Labels/dimensions require metric scale and orientation evidence. Never fit a box.
    if spec['scale'] == 'learned_metric_uncalibrated':
        room = estimate_room(np.asarray(cloud.points), up=None)
    else:
        room = {'status': 'unavailable', 'reason': 'Relative-scale checkpoint has no calibrated meter scale', 'estimated_room_dimensions_m': {'width': None, 'depth': None, 'height': None}}
    export(write, directory / 'room.json', room)
    export(write, directory / 'camera_poses.json', {'coordinate_frame': 'opencv_first_camera_right_down_forward', 'scale': spec['scale'], 'world_to_first': gauge.tolist(), 'cameras': camera_records})
    planes = fit_planes(np.asarray(cloud.points))
    from .lab_accuracy import evaluate
    accuracy = evaluate(np.asarray(cloud.points), views, references or {}, ROOT)
    export(write, directory / 'accuracy.json', accuracy)
    total_time = time.perf_counter() - started
    from services.api.lab.resources import peak_rss
    result = {'geometry_processing_seconds': total_time - export_time, 'export_seconds': export_time, 'geometry_pipeline_total_seconds': total_time, 'raw_point_count': len(raw_points), 'refined_point_count': len(cloud.points),
              'cpu_geometry_peak_rss_bytes': peak_rss(),
              'raw': meshes['raw'], 'refined': meshes['refined'], 'tsdf': tsdf, 'accuracy': accuracy,
              'multi_view_consistency': {'tested_pixels': checked, 'agreed_pixels': agreed, 'agreement': agreed / checked if checked else None, 'interpretation': 'Predicted-depth self-consistency, not accuracy'},
              'plane_candidates': len(planes), 'plane_median_residuals_model_units': [p['residual_median_m'] for p in planes], 'scale': spec['scale'], 'geometry_configuration': cfg,
              'limitations': ['TSDF interpolation stays within the truncated observed support band; gaps/hidden surfaces are not measured.', 'Voxel downsampling affects refined point cloud; grid mesh uses accepted original pixels.', 'Learned/relative scale is not physical room calibration.'],
              'files': {path.name: path.stat().st_size for path in directory.iterdir() if path.is_file()}}
    write(directory / 'geometry.json', result)
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True)
    args = parser.parse_args(); plan = read(args.plan)
    for directory in Path(plan['directory']).glob('run-*'):
        metrics = read(directory / 'inference.json')
        if metrics['status'] != 'completed' or metrics['warmup']: continue
        try:
            process(directory, plan['model'], plan['configuration'], plan.get('references'))
        except Exception as error:
            import traceback; traceback.print_exc()
            write(directory / 'geometry.json', {'status': 'failed', 'error': f'{type(error).__name__}: {error}'})
