"""Loopback-only laboratory HTTP routes; paths remain inside explicit local roots."""
import functools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
import zipfile

from fastapi import Body, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from .common import ID, allowed_path, now, read, write
from .registry import catalogue, status
from .reports import save_reports


def safe(function):
    @functools.wraps(function)
    def wrapped(*args, **kwargs):
        try: return function(*args, **kwargs)
        except (FileNotFoundError, StopIteration) as error: raise HTTPException(404, str(error) or 'Unknown dataset scene/image')
        except (ValueError, KeyError, TypeError) as error: raise HTTPException(422, str(error))
    return wrapped


def mount(app, lab, root):
    root = Path(root); static = Path(__file__).parents[1] / 'visual_demo/static'
    app.state.lab = lab

    @app.get('/lab')
    def page(): return FileResponse(static / 'lab.html')

    @app.post('/api/lab/screenshots', status_code=201)
    async def save_screenshot(request: Request):
        payload = await request.body()
        if len(payload) > 16 * 1024 * 1024: raise HTTPException(413, 'Screenshot maximum 16 MiB')
        if not payload.startswith(b'\x89PNG\r\n\x1a\n'): raise HTTPException(415, 'Actual canvas PNG required')
        key = uuid.uuid4().hex
        directory = allowed_path(root, 'artifacts/lab-exports/screenshots', ['artifacts/lab-exports'])
        directory.mkdir(parents=True, exist_ok=True)
        (directory / (key + '.png')).write_bytes(payload)
        return {'url': '/api/lab/screenshots/' + key, 'file': 'artifacts/lab-exports/screenshots/' + key + '.png'}

    @app.get('/api/lab/screenshots/{key}')
    @safe
    def screenshot(key: str):
        if not ID.fullmatch(key): raise ValueError('Invalid screenshot ID')
        path = allowed_path(root, 'artifacts/lab-exports/screenshots/' + key + '.png', ['artifacts/lab-exports'], True)
        return FileResponse(path, filename='spacelens-actual-view.png')

    @app.get('/api/lab/models')
    @safe
    def models():
        return {'models': [status(root, model) for model in catalogue(root)], 'runtime': lab.runtime(),
                'optimizations': read(root / 'configs/models.json')['optimizations']}

    @app.post('/api/lab/models/{model_id}/{action}', status_code=202)
    @safe
    def model_action(model_id: str, action: str):
        if action not in {'download', 'verify', 'test', 'load', 'unload'}: raise ValueError('Unsupported model action')
        result = lab.action(model_id, action)
        return {**result, 'kind': result.get('kind', 'experiment')}

    @app.get('/api/lab/actions/{action_id}')
    @safe
    def action_status(action_id: str):
        if not ID.fullmatch(action_id): raise ValueError('Invalid action ID')
        directory = lab.directory / 'actions' / action_id
        record = read(directory / 'action.json')
        log = directory / 'runtime.log'
        setup = directory / 'setup.log'
        return {**record, 'log': ((setup.read_text(encoding='utf-8', errors='replace')[-12000:] if setup.exists() else '') + (log.read_text(encoding='utf-8', errors='replace')[-24000:] if log.exists() else ''))}

    @app.get('/api/lab/models/{model_id}/logs')
    @safe
    def model_logs(model_id: str):
        if not ID.fullmatch(model_id): raise ValueError('Invalid model ID')
        logs = []
        for path in sorted((lab.directory / 'actions').glob('*/action.json')):
            record = read(path)
            if record['model_id'] == model_id:
                log = path.parent / 'runtime.log'
                logs.append(json.dumps(record) + '\n' + (log.read_text(encoding='utf-8', errors='replace')[-12000:] if log.exists() else ''))
        state_path = lab.directory / 'model-state' / (model_id + '.json')
        return {'log': '\n\n'.join(logs) if logs else 'No web installation action recorded. See observed registry state below.', 'registry_state': read(state_path) if state_path.exists() else None}

    @app.get('/api/lab/datasets')
    def datasets(): return lab.datasets.list()

    @app.post('/api/lab/datasets', status_code=201)
    @safe
    def create_dataset(body: dict = Body(...)): return lab.datasets.save(body)

    @app.put('/api/lab/datasets/{key}')
    @safe
    def edit_dataset(key: str, body: dict = Body(...)): return lab.datasets.save(body, key)

    @app.post('/api/lab/datasets/import', status_code=201)
    @safe
    def import_dataset(body: dict = Body(...)): return lab.datasets.import_folder(body['name'], body['path'])

    @app.get('/api/lab/datasets/{key}')
    @safe
    def dataset(key: str): return lab.datasets.get(key)

    @app.get('/api/lab/datasets/{key}/{scene_id}/images/{image_id}')
    @safe
    def image(key: str, scene_id: str, image_id: str):
        scene = next(s for s in lab.datasets.get(key)['scenes'] if s['id'] == scene_id)
        record = next(i for i in scene['images'] if i['id'] == image_id)
        return FileResponse(allowed_path(root, record['path'], ['data', '.cache/vendor/MoGe/example_images'], True))

    @app.post('/api/lab/references', status_code=201)
    async def upload_reference(file: UploadFile = File(...)):
        suffix = Path(file.filename or '').suffix.lower()
        if suffix not in {'.ply', '.npy', '.npz', '.json'}: raise HTTPException(415, 'Reference types: PLY/NPY/NPZ/JSON')
        path = root / 'data/lab/references' / (uuid.uuid4().hex + suffix); path.parent.mkdir(parents=True, exist_ok=True)
        size = 0
        try:
            with path.open('wb') as output:
                while chunk := await file.read(65536):
                    size += len(chunk)
                    if size > 128 * 1024 * 1024: raise HTTPException(413, 'Reference maximum 128 MiB')
                    output.write(chunk)
        except Exception:
            path.unlink(missing_ok=True); raise
        finally: await file.close()
        return {'path': path.relative_to(root).as_posix(), 'name': Path(file.filename or '').name, 'bytes': size,
                'note': 'Attachment only; accuracy requires a valid alignment/calibration protocol, never automatic ground truth'}

    @app.post('/api/lab/experiments', status_code=202)
    @safe
    def create_experiment(body: dict = Body(...)): return lab.create(body)

    @app.get('/api/lab/experiments')
    def history(): return lab.history()

    @app.get('/api/lab/experiments/{key}')
    @safe
    def experiment(key: str):
        record = lab.get(key); record['rows'] = lab.rows(key)
        directory = lab.location(key)
        if record.get('current_unit'):
            path = directory / record['current_unit'] / 'progress.json'
            record['current_progress'] = read(path) if path.exists() else None
        record['completed_runs'] = sum(row['status'] == 'completed' for row in record['rows'])
        record['failed_runs'] = sum(row['status'] == 'failed' for row in record['rows'])
        return record

    @app.post('/api/lab/experiments/{key}/cancel')
    @safe
    def cancel(key: str): return lab.cancel(key)

    @app.post('/api/lab/experiments/{key}/rerun', status_code=202)
    @safe
    def rerun(key: str):
        body = dict(lab.get(key)['configuration']); body['name'] += ' — rerun'
        return lab.create(body)

    @app.post('/api/lab/experiments/{key}/retry', status_code=202)
    @safe
    def retry(key: str):
        failed = [row for row in lab.rows(key) if row['status'] == 'failed']
        if not failed: raise ValueError('No failed runs to retry')
        # Each failed measured configuration is retried once in a new experiment;
        # original rows, settings and errors remain immutable.
        previous = lab.get(key)['configuration']; body = dict(previous)
        body.update(name=lab.get(key)['name'] + ' — retry failed configurations', repeats=1, warmups=0,
                    configurations=list({json.dumps(r['configuration'], sort_keys=True): r['configuration'] for r in failed}.values()),
                    scene_ids=sorted({r['scene_id'] for r in failed}), subsets=sorted({r['requested_subset'] for r in failed}))
        units = [unit for unit in read(lab.location(key) / 'plans.json') if any(row['unit_id'] == unit['id'] for row in failed)]
        for unit in units:
            unit['retry_repeats'] = sum(row['unit_id'] == unit['id'] for row in failed)
            unit['retry_of'] = {'experiment_id': key, 'run_ids': [row['id'] for row in failed if row['unit_id'] == unit['id']]}
        return lab.create(body, retry_units=units, dataset_override=read(lab.location(key) / 'dataset_manifest.json'))

    @app.post('/api/lab/experiments/{key}/save')
    @safe
    def save(key: str):
        record = lab.update(key, last_saved_utc=now())
        save_reports(lab.location(key), lab.rows(key), record)
        return record

    @app.post('/api/lab/experiments/{key}/selected')
    @safe
    def selected(key: str, body: dict = Body(...)):
        rows = [r for r in lab.rows(key) if r['id'] in body.get('run_ids', [])]
        if not rows: raise ValueError('Select actual runs to export')
        directory = lab.location(key); name = 'selection-' + uuid.uuid4().hex + '.zip'
        with zipfile.ZipFile(directory / name, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('selected-results.json', json.dumps(rows, indent=2))
            for row in rows:
                path = directory / row['unit_id'] / row['run_id']
                for artifact in path.glob('*'):
                    if artifact.is_file(): archive.write(artifact, artifact.relative_to(directory).as_posix())
        return {'url': f'/api/lab/experiments/{key}/files/{name}'}

    @app.get('/api/lab/experiments/{key}/files/{relative:path}')
    @safe
    def asset(key: str, relative: str):
        directory = lab.location(key); path = (directory / relative).resolve()
        if not path.is_relative_to(directory.resolve()) or not path.is_file(): raise FileNotFoundError('Unknown experiment artifact')
        if path.suffix not in {'.json', '.png', '.glb', '.ply', '.npz', '.npy', '.svg', '.csv', '.xlsx', '.zip', '.md', '.log'}: raise ValueError('Unsupported artifact')
        return FileResponse(path, filename=path.name)

    @app.post('/api/lab/experiments/{key}/open-folder')
    @safe
    def open_folder(key: str):
        directory = lab.location(key)
        if os.name == 'nt': os.startfile(str(directory))
        else: subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open', str(directory)])
        return {'requested': True, 'directory': str(directory)}

    @app.delete('/api/lab/experiments/{key}')
    @safe
    def delete(key: str, body: dict = Body(...)):
        if body.get('confirm') != key: raise ValueError('Explicit experiment-ID confirmation required')
        if lab.get(key)['status'] in {'running', 'queued', 'cancelling'}: raise ValueError('Cancel/finish active experiment before deleting')
        source = lab.location(key); trash = allowed_path(root, 'artifacts/lab-exports/trash/' + key, ['artifacts/lab-exports'])
        trash.parent.mkdir(parents=True, exist_ok=True)
        if trash.exists(): raise ValueError('Existing trash entry; no overwrite')
        shutil.move(str(source), str(trash))
        with lab.mutex:
            index = read(lab.index_path); index.pop(key); write(lab.index_path, index)
        return {'deleted': True, 'recovery_path': trash.relative_to(root).as_posix()}
