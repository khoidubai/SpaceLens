"""Compare actual matched outputs with explicit pose-based consistency proxies."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE))


def compare(root, mv, baseline):
    import numpy as np
    from PIL import Image, ImageDraw
    from ml.defurnishing.geometry import project, export_scene
    metrics = json.loads((mv / 'metrics.json').read_text())
    if metrics['case'] != 'desk' or metrics['status'] != 'completed_appearance_pilot':
        raise ValueError('Completed matched two-view Desk run required')
    order = metrics['view_order']
    previous = root / 'artifacts/phase1b/defurnish-pilots/desk-full-001/views'
    original = root / 'artifacts/visual-demo/jobs/0488216acbed442b972f5f125e220d37/full/views'
    views, columns = [], []
    for index, original_index in enumerate(order):
        old, raw = previous / f'{original_index:02d}', original / f'{original_index:02d}'
        camera = json.loads((raw / 'camera.json').read_text())
        depth = np.load(old / 'completed-depth.npy', allow_pickle=False)
        points = np.load(raw / 'pointmap.npy', allow_pickle=False)
        inferred = np.load(old / 'inferred.npy', allow_pickle=False)
        valid = np.load(old / 'completed-valid.npy', allow_pickle=False)
        k = np.array(camera['intrinsics_pixels']); y, x = np.mgrid[:depth.shape[0], :depth.shape[1]]
        rays = np.stack([(x - k[0, 2]) / k[0, 0], (y - k[1, 2]) / k[1, 1], np.ones_like(x)], axis=-1)
        points = points.copy(); points[inferred] = (rays * depth[..., None])[inferred]
        source = Image.open(old / 'source-rgb.png').convert('RGB')
        prior = Image.open(old / 'empty-rgb.png').convert('RGB')
        matched = Image.open(baseline / f'output-{index:02d}.png').convert('RGB')
        current = Image.open(mv / f'output-{index:02d}.png').convert('RGB')
        mask = np.array(Image.open(old / 'furniture-mask.png')) > 0
        assert np.array_equal(np.array(current)[~mask], np.array(source)[~mask]) if index else True
        columns.append([source, prior, matched, current])
        views.append({'pose': np.array(camera['extrinsics']['camera_to_local']), 'intrinsics': k,
            'depth': depth, 'clean_depth': depth, 'points': points, 'clean_points': points,
            'valid': valid, 'clean_valid': valid, 'mask': mask, 'inferred': inferred,
            'clean_rgb': np.array(current)})
    v = views[1]; matrix = v['pose']; world = v['points'] @ matrix[:3, :3].T + matrix[:3, 3]
    x, y, z, inside = project(world, views[0])
    support = inside & v['valid'] & views[0]['valid'][y, x] & v['mask']
    support &= np.abs(views[0]['depth'][y, x] - z) < .03 + .03 * np.maximum(z, 0)
    scores = {}
    for label, column in [('prior_sd512_with_reprojection', 1), ('matched_sd256_no_reprojection', 2), ('mv256_no_reprojection', 3)]:
        a, b = np.array(columns[0][column]).astype(float), np.array(columns[1][column]).astype(float)
        errors = np.abs(b - a[y, x])[support]
        scores[label] = {'visible_removed_support_pixels': int(support.sum()),
            'reprojection_rgb_mae_0_255': float(errors.mean()) if len(errors) else None,
            'median_pixel_rgb_mae': float(np.median(errors.mean(axis=1))) if len(errors) else None}
    # Actual3D export changes appearance only; prior geometry/masks remain immutable.
    geometry = export_scene(views, mv, 2)
    report = {'comparison': scores, 'geometry': geometry,
        'scope': 'Same actual two views,masks,fixed edited anchor; matchedSD andMV256,no explicit texture warp. Prior512 output additionally used depth reprojection.',
        'limitations': ['Predicted uncalibrated poses/depth and view-dependent lighting confound photometric discrepancy',
            'Lower discrepancy can result from blur; this is not accuracy or proof of furniture removal',
            'Anchor image is generated prior output,not an empty ground-truth reference',
            'GLB preserves prior partial completed geometry; MVInpainter does not reconstruct new geometry'],
        'original_pixels_preserved_outside_target_mask': True, 'calibrated_dimensions': None}
    collage = Image.new('RGB', (4 * 518, 2 * (392 + 36)), '#182332')
    draw = ImageDraw.Draw(collage)
    titles = ['Actual input', 'Prior SD512 + reprojection', 'Matched SD256,50steps', 'MVInpainter256,50steps']
    for row in range(2):
        for column in range(4):
            collage.paste(columns[row][column].resize((518, 392)), (column * 518, row * 428 + 36))
            draw.text((column * 518 + 8, row * 428 + 9), titles[column] + (' (fixed reference)' if row == 0 and column > 0 else ''), fill='white')
    collage.save(mv / 'comparison.png')
    report['artifacts'] = []
    for path in sorted(mv.iterdir()):
        if path.is_file() and path.name != 'comparison.json':
            with path.open('rb') as stream: digest = hashlib.file_digest(stream, 'sha256').hexdigest()
            report['artifacts'].append({'path': path.name, 'bytes': path.stat().st_size, 'sha256': digest})
    (mv / 'comparison.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'artifacts'}, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root', required=True, type=Path)
    p.add_argument('--mv-run', required=True, type=Path)
    p.add_argument('--baseline', required=True, type=Path)
    a = p.parse_args(); compare(a.data_root, a.mv_run, a.baseline)
