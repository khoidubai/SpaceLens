"""Verify files actually downloaded from the manual editor (not reconstruction)."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
import trimesh
import jsonschema


def verify(json_path, glb_path):
    document = json.loads(json_path.read_text(encoding='utf-8'))
    contract = Path(__file__).resolve().parents[1] / 'packages/contracts/parametric-room.schema.json'
    jsonschema.validate(document, json.loads(contract.read_text(encoding='utf-8')))
    assert document['schema_version'] == 'spacelens.parametric-room/1.0'
    assert document['provenance']['mode'] == 'manual_phase_1a'
    binary = glb_path.read_bytes()
    assert binary[:4] == b'glTF' and struct.unpack_from('<I', binary, 4)[0] == 2
    chunk_size = struct.unpack_from('<I', binary, 12)[0]
    metadata = json.loads(binary[20:20 + chunk_size])
    source = next(n['extras'] for n in metadata['nodes'] if n.get('name') == 'SpaceLens_manual_room')
    assert source['room'] == document['room'] and source['elements'] == document['elements']
    assert source['provenance'] == document['provenance'] and source['units'] == 'm'
    assert source.get('furniture', []) == document.get('furniture', [])
    furniture_nodes = {n['extras']['furniture_id']: n for n in metadata['nodes'] if n.get('extras', {}).get('furniture_id')}
    assert set(furniture_nodes) == {f['id'] for f in document.get('furniture', [])}
    for item in document.get('furniture', []):
        node = furniture_nodes[item['id']]
        assert node['extras']['color'] == item['color'] and node['children']
    if document.get('reconstruction_proposal'):
        assert source['reconstruction_proposal'] == document['reconstruction_proposal']
    scene = trimesh.load(glb_path, force='scene')
    r = document['room']; t = r['wall_thickness']
    panels = {wall: [] for wall in ['front', 'back', 'left', 'right']}
    counts = {'floor': 0, 'ceiling': 0, 'columns': 0}
    for node in scene.graph.nodes_geometry:
        transform, geometry = scene.graph[node]
        mesh = scene.geometry[geometry]
        assert np.isfinite(mesh.vertices).all() and len(mesh.faces) > 0
        bounds = trimesh.transform_points(mesh.vertices, transform)
        minimum, maximum = bounds.min(axis=0), bounds.max(axis=0)
        ancestor = node; wall = None
        while ancestor in scene.graph.transforms.parents:
            ancestor = scene.graph.transforms.parents[ancestor]
            if ancestor in ['wall_front', 'wall_back', 'wall_left', 'wall_right']:
                wall = ancestor[5:]
        if node.startswith('wall_panel') and wall:
            panels[wall].append((minimum, maximum))
        if node == 'floor':
            counts['floor'] += 1
            assert np.allclose(minimum, [-t, -t, -t], atol=1e-5)
            assert np.allclose(maximum, [r['width'] + t, 0, r['length'] + t], atol=1e-5)
        if node == 'ceiling':
            counts['ceiling'] += 1
            assert np.isclose(minimum[1], r['height'], atol=1e-5)
        if node.startswith('column_body'):
            counts['columns'] += 1
            parent = scene.graph.transforms.parents[node]
            element = next(e for e in document['elements'] if parent == 'column_' + e['id'])
            assert np.allclose(minimum, [element['position']['x'], 0, element['position']['z']], atol=1e-5)
            assert np.allclose(maximum - minimum, [element['width'], element['height'], element['depth']], atol=1e-5)
        assert not any(word in node.lower() for word in ['gridhelper', 'boxhelper', 'axeshelper'])
    assert counts['floor'] == counts['ceiling'] == 1
    assert counts['columns'] == sum(e['type'] == 'column' for e in document['elements'])
    for wall, rectangles in panels.items():
        axis = 0 if wall in ['front', 'back'] else 2
        actual_area = sum((b[axis] - a[axis]) * (b[1] - a[1]) for a, b in rectangles)
        openings = [e for e in document['elements'] if e['type'] != 'column' and e['wall'] == wall]
        length = r['width'] if axis == 0 else r['length']
        expected_area = length * r['height'] - sum(e['width'] * e['height'] for e in openings)
        assert np.isclose(actual_area, expected_area, atol=1e-4), (wall, actual_area, expected_area)
        for e in openings:
            u = e['offset'] + e['width'] / 2
            v = (e.get('sill', 0) if e['type'] == 'window' else 0) + e['height'] / 2
            assert not any(a[axis] < u < b[axis] and a[1] < v < b[1] for a, b in rectangles), 'Opening covered by wall geometry'
    return {'status': 'pass', 'scope': 'Actual browser-exported user-defined parametric fixture; no AI accuracy claim',
        'room': r, 'element_count': len(document['elements']), 'furniture_count': len(furniture_nodes), 'reference_count': len(document['reference_images']),
        'glb_world_bounds': scene.bounds.tolist(), 'mesh_nodes': len(scene.graph.nodes_geometry),
        'wall_panel_counts': {key: len(value) for key, value in panels.items()}, 'structural_counts': counts,
        'files': {path.name: {'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in [json_path, glb_path]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, required=True)
    parser.add_argument('--glb', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        raise FileExistsError('Use a fresh verification report path')
    result = verify(args.json, args.glb)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('PASS: actual exported room dimensions, four wall opening areas, complete shell and helper exclusion')


if __name__ == '__main__':
    main()
