"""Verify actual main-demo model inference and exported artifacts, without mock data."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import time
import urllib.request
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765')
    parser.add_argument('--model', default='pi3x')
    parser.add_argument('--mode', choices=['quick', 'multi'], default='quick')
    parser.add_argument('--verify-id', action='append', default=[])
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        raise FileExistsError('Use a fresh report path')

    def raw(path, body=None):
        request = urllib.request.Request(args.url + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={'Origin': args.url, 'Content-Type': 'application/json'})
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read()

    def request(path, body=None):
        return json.loads(raw(path, body))

    case = next(c for c in request('/api/cases') if c['id'] == 'official-desk')
    inputs = case['input_ids'][:1] if args.mode == 'quick' else case['input_ids']
    job = request('/api/demo/jobs', {'model_id': args.model, 'mode': args.mode,
        'input_ids': inputs, 'case_id': case['id'], 'same_scene': case['same_scene']})
    print('REAL GPU JOB', job['id'], flush=True)
    started = time.monotonic()
    while True:
        status = request('/api/lab/experiments/' + job['id'])
        if status['status'] not in {'queued', 'running', 'cancelling'}:
            assert status['status'] == 'completed', status
            break
        if time.monotonic() - started > 600:
            raise TimeoutError(job['id'])
        time.sleep(1)

    verified = []
    for key in [*args.verify_id, job['id']]:
        result = request('/api/demo/runs/' + key)
        metrics = result['metrics']
        assert metrics['timings_seconds']['inference'] > 0
        assert metrics['gpu_peak_allocated_bytes'] > 0
        assert metrics['geometry']['valid_points'] > 0
        assert all(v is None for v in result['room']['estimated_room_dimensions_m'].values())
        assert any(r['id'] == key for r in request('/api/demo/runs'))
        files = {}
        for name, magic in [('full_mesh', b'glTF'), ('simplified_mesh', b'glTF'),
                            ('pointcloud', b'ply'), ('depth_preview', b'\x89PNG'), ('numeric_maps', b'PK')]:
            data = raw(result['files'][name])
            assert data.startswith(magic), name
            files[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        for view in result['views']:
            assert raw(view['depth']).startswith(b'\x89PNG')
        assert json.loads(raw(result['files']['room'])) == result['room']
        assert json.loads(raw(result['files']['camera_poses']))
        export = raw(result['files']['export'])
        with zipfile.ZipFile(io.BytesIO(export)) as archive:
            assert archive.testzip() is None
            assert any(name.endswith('/raw.glb') for name in archive.namelist())
        files['export'] = {'bytes': len(export), 'sha256': hashlib.sha256(export).hexdigest()}
        verified.append({'id': key, 'result': result, 'verified_files': files})
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({'status': 'pass', 'runs': verified}, indent=2) + '\n', encoding='utf-8')
    print('PASS', len(verified), 'actual reconstructions and exports', flush=True)


if __name__ == '__main__':
    main()
