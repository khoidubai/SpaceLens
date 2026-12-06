"""Live, real GPU failure/retry/cancellation/residency acceptance checks (no mocks)."""
import argparse
import io
import json
from pathlib import Path
import time
import urllib.request
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765')
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists(): raise FileExistsError('Use a new report path')
    def request(path, body=None):
        req = urllib.request.Request(args.url + path, data=json.dumps(body).encode() if body is not None else None,
                                     headers={'Content-Type': 'application/json', 'Origin': args.url})
        with urllib.request.urlopen(req, timeout=90) as response: return json.load(response)
    def wait(path):
        start = time.monotonic()
        while True:
            value = request(path)
            if value['status'] not in {'queued', 'running', 'cancelling'}: return value
            if time.monotonic() - start > 900: raise TimeoutError(path)
            time.sleep(.5)
    base = {'name': 'Real bounded allocator OOM and continuation', 'dataset_id': 'official-indoor', 'scene_ids': ['official-desk'],
            'subsets': [2], 'repeats': 1, 'warmups': 0, 'memory_fraction': .2, 'retention': 'all',
            'output_directory': 'artifacts/benchmarks/control-e2e', 'configurations': [
                {'model_id': key, 'resolution': 280, 'precision': 'bf16', 'geometry': {}} for key in ['da3-large', 'da3-small']]}
    result = {'status': 'running'}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    def save(): args.report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    experiment = request('/api/lab/experiments', base); print('OOM test', experiment['id'], flush=True)
    result['oom'] = wait('/api/lab/experiments/' + experiment['id']); save()
    assert result['oom']['status'] == 'completed_with_failures', result['oom']
    failed = [r for r in result['oom']['rows'] if r['status'] == 'failed']
    assert len(failed) == 1 and failed[0]['model_id'] == 'da3-large' and failed[0].get('oom'), failed
    assert any(r['model_id'] == 'da3-small' and r['status'] == 'completed' for r in result['oom']['rows'])
    retried = request('/api/lab/experiments/' + experiment['id'] + '/retry', {})
    result['retry'] = wait('/api/lab/experiments/' + retried['id']); save()
    assert result['retry']['total_units'] == 1 and len(result['retry']['rows']) == 1
    assert result['retry']['rows'][0]['model_id'] == 'da3-large' and result['retry']['rows'][0]['status'] == 'failed'
    body = {**base, 'name': 'Actual cancellation', 'configurations': [base['configurations'][1]], 'repeats': 100, 'memory_fraction': .9}
    cancelled = request('/api/lab/experiments', body)
    start = time.monotonic()
    while True:
        active = request('/api/lab/experiments/' + cancelled['id'])
        if active.get('rows'): break
        if time.monotonic() - start > 120: raise TimeoutError('No completed GPU inference before cancellation')
        time.sleep(.2)
    request('/api/lab/experiments/' + cancelled['id'] + '/cancel', {})
    result['cancel'] = wait('/api/lab/experiments/' + cancelled['id']); save()
    assert result['cancel']['status'] == 'cancelled' and len(result['cancel']['rows']) < 100
    action = request('/api/lab/models/da3-base/load', {})
    result['load'] = wait('/api/lab/actions/' + action['id']); save()
    assert result['load']['status'] == 'completed'
    assert request('/api/lab/models')['runtime']['status'] == 'loaded'
    assert request('/api/health')['busy'] is True
    action = request('/api/lab/models/da3-base/unload', {})
    result['unload'] = wait('/api/lab/actions/' + action['id'])
    result['runtime_after_unload'] = request('/api/lab/models')['runtime']; save()
    assert result['unload']['status'] == 'completed' and result['runtime_after_unload']['status'] == 'unloaded'
    cleanup = result['runtime_after_unload']['last_cleanup']
    assert cleanup['allocated_after_unload'] == 0 and cleanup['reserved_after_unload'] == 0, cleanup
    assert request('/api/health')['busy'] is False
    body = {**base, 'name': 'Post-cancel real inference and metrics retention', 'configurations': [base['configurations'][1]],
            'memory_fraction': .9, 'retention': 'metrics'}
    final = request('/api/lab/experiments', body)
    result['post_cancel'] = wait('/api/lab/experiments/' + final['id']); save()
    assert result['post_cancel']['status'] == 'completed'
    # The completed API state must make the entire ZIP immediately readable.
    url = args.url + '/api/lab/experiments/' + final['id'] + '/files/'
    with urllib.request.urlopen(url + 'experiment.zip', timeout=60) as response: data = response.read()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        assert archive.testzip() is None
        assert not any(n.endswith(('.npz', '.png', '.ply', '.glb')) for n in archive.namelist())
        assert 'source_snapshot.json' in archive.namelist()
    row = result['post_cancel']['rows'][0]
    assert row['geometry_processing_seconds'] > 0 and row['export_seconds'] > 0
    result['status'] = 'pass'; save(); print('CONTROL E2E PASS', flush=True)


if __name__ == '__main__': main()
