"""Actual upload/inference/proposal/review checks on official paired room photos."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import urllib.error
import urllib.request
import uuid

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765')
    parser.add_argument('--input-root', type=Path, default=ROOT)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists(): raise FileExistsError('Use a fresh report path')

    def raw(path, body=None, content_type='application/json'):
        request = urllib.request.Request(args.url + path, data=body, headers={'Origin': args.url, 'Content-Type': content_type})
        with urllib.request.urlopen(request, timeout=60) as response: return response.read()

    def request(path, body=None):
        return json.loads(raw(path, json.dumps(body).encode() if body is not None else None))

    def rejected(path, body):
        try: request(path, body)
        except urllib.error.HTTPError as error:
            assert error.code == 422, error.code
        else: raise AssertionError('Expected missing/invalid input rejection')

    report = {'status': 'running', 'scope': 'Actual official Desk photos; existing pinned MoGe/MapAnything. Functional check, not accuracy benchmark.',
        'review_fixture': '5x4x3m and0.15m wall thickness explicitly entered by test operator, not predicted dimensions', 'runs': []}
    args.report.parent.mkdir(parents=True, exist_ok=True)

    def save(): args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')

    save()
    try:
        ids = []
        for i in range(2):
            path = args.input_root / f'data/test-cases/official-desk/inputs/view-{i:02d}.jpg'
            data = path.read_bytes(); boundary = uuid.uuid4().hex
            payload = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()
                       + data + f'\r\n--{boundary}--\r\n'.encode())
            image = json.loads(raw('/api/uploads', payload, 'multipart/form-data; boundary=' + boundary))
            assert raw(image['url']) == data
            ids.append(image['id'])
        rejected('/api/phase1b/jobs', {'mode': 'multi', 'input_ids': [ids[0], ids[0]], 'same_scene': True})
        duplicate = json.loads(raw('/api/uploads', payload, 'multipart/form-data; boundary=' + boundary))
        assert duplicate['id'] != ids[1]
        rejected('/api/phase1b/jobs', {'mode': 'multi', 'input_ids': [ids[1], duplicate['id']], 'same_scene': True})
        for mode, inputs in [('quick', ids[:1]), ('multi', ids)]:
            job = request('/api/phase1b/jobs', {'mode': mode, 'input_ids': inputs, 'same_scene': mode == 'multi', 'assume_upright': False})
            print('REAL', mode, job['id'], flush=True)
            started = time.monotonic()
            while True:
                state = request('/api/jobs/' + job['id'])
                if state['status'] in {'completed', 'failed'}: break
                if time.monotonic() - started > 600: raise TimeoutError(job['id'])
                time.sleep(.8)
            assert state['status'] == 'completed', state
            result = request('/api/demo/runs/' + job['id'])
            source_room = result['room']
            proposal = request('/api/phase1b/proposals', {'run_id': job['id']})
            jsonschema.validate(proposal, json.loads((ROOT / 'packages/contracts/room-proposal.schema.json').read_text()))
            assert all(d['value'] is None for d in proposal['dimensions'].values())
            assert proposal['wall_thickness']['value'] is None
            assert all(p['semantic_label_verified'] is False for p in proposal['planes'])
            assert proposal['source']['metric_accuracy_verified'] is False
            assert proposal['openings'] == proposal['columns'] == []
            prefix = '/api/phase1b/proposals/' + proposal['id']
            rejected(prefix + '/reviews', {'dimensions': {}, 'confirm_rectangular_shell': True})
            estimates = request(prefix + '/suggestions', {'assignments': {}})
            assert all(value['value'] is None for value in estimates.values())
            reviewed = request(prefix + '/reviews', {'name': 'Phase1B protocol fixture', 'assignments': {},
                'dimensions': {key: {'value': value, 'source': 'user_entered'} for key, value in [('width', 5), ('length', 4), ('height', 3)]},
                'wall_thickness': .15, 'confirm_rectangular_shell': True})
            document = reviewed['editor_document']
            jsonschema.validate(document, json.loads((ROOT / 'packages/contracts/parametric-room.schema.json').read_text()))
            assert document['reconstruction_proposal']['source_run_id'] == job['id']
            assert request('/api/phase1b/reviews/' + reviewed['id']) == reviewed
            assert request('/api/demo/runs/' + job['id'])['room'] == source_room
            for key, magic in [('full_mesh', b'glTF'), ('pointcloud', b'ply'), ('depth_preview', b'\x89PNG')]:
                assert raw(result['files'][key]).startswith(magic), key
            report['runs'].append({'mode': mode, 'run_id': job['id'], 'proposal_id': proposal['id'], 'review_id': reviewed['id'],
                'editor_url': reviewed['editor_url'], 'planes': len(proposal['planes']), 'unknown_dimensions': proposal['dimensions'],
                'source': proposal['source'], 'metrics': result['metrics'], 'total_processing_seconds': result['total_processing_seconds'],
                'total_processing_scope': result['total_processing_scope'],
                'proposal_sha256': hashlib.sha256(json.dumps(proposal, sort_keys=True).encode()).hexdigest(), 'source_unchanged': True})
            save()
        assert len(request('/api/phase1b/proposals')) >= 2
        report['status'] = 'pass'; save(); print('PASS: real Quick/Multi proposals, unknowns, review and original evidence preservation', flush=True)
    except BaseException as error:
        report.update(status='failed', error=type(error).__name__ + ': ' + str(error)); save(); raise


if __name__ == '__main__': main()
