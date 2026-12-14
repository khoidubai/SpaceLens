"""Independently verify actual pilot exports and source immutability, not accuracy."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify(source, output, overview=False):
    import numpy as np
    from PIL import Image
    import trimesh
    metrics = json.loads((output / 'metrics.json').read_text())
    room = json.loads((output / 'room.json').read_text())
    source_views = sorted((source / 'views').glob('[0-9][0-9]')) if (source / 'views').exists() else [source]
    output_views = sorted((output / 'views').glob('[0-9][0-9]'))
    assert len(source_views) == len(output_views) == metrics['view_count']
    for index, (original, result) in enumerate(zip(source_views, output_views)):
        for name, expected in metrics['input_artifact_sha256'][index].items():
            assert digest(original / name) == expected, 'Source changed: ' + name
        rgb = np.array(Image.open(original / 'input_rgb.png').convert('RGB'))
        clean = np.array(Image.open(result / 'empty-rgb.png').convert('RGB'))
        mask = np.array(Image.open(result / 'furniture-mask.png')) > 0
        inferred = np.load(result / 'inferred.npy', allow_pickle=False)
        valid = np.load(result / 'completed-valid.npy', allow_pickle=False)
        assert clean.shape == rgb.shape
        assert np.array_equal(clean[~mask], rgb[~mask]), 'Unmasked captured pixels changed'
        assert not (inferred & ~mask).any(), 'Inferred geometry lacks removal provenance'
        assert not (valid & mask & ~inferred).any(), 'Removed unsupported geometry was retained'
        assert int(inferred.sum()) == metrics['geometry_support'][index]['inferred_pixels']
    assert all(value is None for value in room['dimensions'].values())
    assert room['scale_calibrated'] is False and room['complete_room_verified'] is False
    scene = trimesh.load(output / 'empty.glb', force='scene')
    assert sum(len(mesh.faces) for mesh in scene.geometry.values()) == metrics['geometry']['triangles']
    assert all(np.isfinite(mesh.vertices).all() for mesh in scene.geometry.values())
    assert all(mesh.visual.kind == 'texture' for mesh in scene.geometry.values())
    cloud = trimesh.load(output / 'empty.ply')
    assert len(cloud.vertices) == metrics['geometry']['point_count']
    with zipfile.ZipFile(output / 'results.zip') as archive:
        assert archive.testzip() is None
        assert 'empty.glb' in archive.namelist() and 'room.json' in archive.namelist()
    report = {'functional_export_checks': 'PASS', 'quality_gate': 'NOT_ESTABLISHED_BY_THIS_CHECK',
        'source_immutable': True, 'original_pixels_preserved_outside_mask': True,
        'unknown_dimensions_remain_null': True, 'mesh_geometry_count': len(scene.geometry),
        'triangles': metrics['geometry']['triangles'], 'point_count': len(cloud.vertices),
        'artifacts': [{'path': str(p.relative_to(output)).replace('\\', '/'),
                       'size_bytes': p.stat().st_size, 'sha256': digest(p)}
                      for p in sorted(output.rglob('*')) if p.is_file() and p.name not in {'verification.json', 'overview.png'}]}
    if overview:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig = plt.figure(figsize=(14, 8))
        for index, name in enumerate(['source-rgb.png', 'mask-overlay.png', 'empty-rgb.png']):
            ax = fig.add_subplot(2, 3, index + 1)
            ax.imshow(Image.open(output_views[0] / name))
            ax.set_title(['Actual input', 'Predicted removal mask', 'Generated background (quality not approved)'][index])
            ax.axis('off')
        vertices, colors = np.asarray(cloud.vertices), np.asarray(cloud.colors)[:, :3] / 255
        selection = np.linspace(0, len(vertices) - 1, min(18000, len(vertices)), dtype=int)
        vertices, colors = vertices[selection] * [1, -1, -1], colors[selection]
        for index, angle in enumerate([-90, -50, 0]):
            ax = fig.add_subplot(2, 3, index + 4, projection='3d')
            ax.scatter(vertices[:, 0], vertices[:, 2], vertices[:, 1], c=colors, s=.4)
            ax.set_box_aspect(np.maximum(np.ptp(vertices[:, [0, 2, 1]], axis=0), .01))
            ax.view_init(elev=12, azim=angle)
            ax.set_title(f'Actual exported point cloud, azimuth {angle}')
            ax.set_xlabel('X'); ax.set_ylabel('Z'); ax.set_zlabel('Y')
        fig.suptitle('Measured pilot output — partial inferred geometry, not a verified empty room')
        fig.tight_layout()
        fig.savefig(output / 'overview.png', dpi=130)
        plt.close(fig)
    (output / 'verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'artifacts'}, indent=2))
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--overview', action='store_true')
    args = p.parse_args()
    verify(args.source, args.output, args.overview)
