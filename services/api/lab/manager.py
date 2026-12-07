"""Sequential, cancellable, restart-durable benchmark execution and model residency."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import uuid
import zipfile

from .common import ID, allowed_path, digest, now, read, write
from .datasets import Datasets
from .registry import catalogue, interpreter, model_by_id, status, validate_config
from .reports import save_reports


class Laboratory:
    def __init__(self, root, gpu_lock):
        self.root, self.gpu_lock = Path(root), gpu_lock
        self.directory = self.root / 'artifacts/lab'
        self.directory.mkdir(parents=True, exist_ok=True)
        self.datasets = Datasets(root)
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='lab-gpu')
        self.io_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='lab-model-io')
        self.mutex = threading.RLock()
        self.cancelled = set(); self.processes = {}; self.resident = None
        self.last_cleanup = None
        self.index_path = self.directory / 'experiments-index.json'
        if not self.index_path.exists(): write(self.index_path, {})

    def recover(self):
        self.datasets.bootstrap()
        for exp in self.history():
            if exp['status'] in {'running', 'queued', 'cancelling'}:
                self.update(exp['id'], status='interrupted', error='Server restarted; completed run records were preserved')

    def location(self, key):
        if not ID.fullmatch(key): raise ValueError('Invalid experiment ID')
        location = read(self.index_path).get(key)
        if not location: raise FileNotFoundError('Unknown experiment')
        return allowed_path(self.root, location, ['artifacts/benchmarks', 'artifacts/lab-exports'], True)

    def get(self, key):
        return read(self.location(key) / 'experiment.json')

    def update(self, key, **values):
        with self.mutex:
            path = self.location(key) / 'experiment.json'; record = read(path)
            record.update(values, updated_utc=now()); write(path, record)
            return record

    def history(self):
        rows = []
        for key in read(self.index_path):
            try: rows.append(self.get(key))
            except (OSError, ValueError): pass
        return sorted(rows, key=lambda x: x['created_utc'], reverse=True)

    def create(self, body, *, retry_units=None, dataset_override=None):
        from ml.reconstruction.lab_geometry import validate_geometry
        name = str(body.get('name', '')).strip()
        if not name or len(name) > 120: raise ValueError('Experiment name required, at most 120 characters')
        repeats, warmups = int(body.get('repeats', 1)), int(body.get('warmups', 0))
        if not 1 <= repeats <= 100 or not 0 <= warmups <= 20: raise ValueError('Repeats 1–100, warmups 0–20')
        if body.get('retention', 'all') not in {'all', 'models', 'metrics'}: raise ValueError('Unknown retention policy')
        fraction = float(body.get('memory_fraction', .9))
        if not .2 <= fraction <= .95: raise ValueError('Memory fraction must be 0.2–0.95')
        dataset = dataset_override or self.datasets.get(body['dataset_id'])
        scenes = [s for s in dataset['scenes'] if s['id'] in body.get('scene_ids', [s['id'] for s in dataset['scenes']])]
        if not scenes: raise ValueError('Select an existing scene')
        subsets = sorted(set(int(x) for x in body.get('subsets', [1])))
        if not subsets or any(x not in {1, 2, 3, 4, 8, 16, 32} for x in subsets): raise ValueError('Allowed subsets: 1,2,3,4,8,16,32')
        configs = body.get('configurations', [])
        if not 1 <= len(configs) <= 32: raise ValueError('Select 1–32 explicit model configurations')
        plans = []
        for config in configs:
            if set(config) - {'model_id', 'resolution', 'precision', 'confidence', 'geometry', 'optimization'}: raise ValueError('Unknown configuration field')
            spec = model_by_id(self.root, config['model_id'])
            if not status(self.root, spec)['checkpoint_present']: raise ValueError('Checkpoint missing: ' + spec['id'])
            validate_geometry(config.get('geometry', {}))
            config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:12]
            for scene in scenes:
                for count in subsets:
                    if count > len(scene['images']): raise ValueError(f"Scene {scene['name']} has only {len(scene['images'])} images; subset {count} cannot be fabricated")
                    images = scene['images'][:count]
                    batches = [[image] for image in images] if spec['family'] == 'moge2' else [images]
                    for batch in batches:
                        validate_config(spec, config, len(batch))
                        if len(batch) > 1 and not scene.get('same_scene_assertion', False): raise ValueError('Multi-view scene assertion required')
                        for image in batch:
                            path = allowed_path(self.root, image['path'], ['data', '.cache/vendor/MoGe/example_images'], True)
                            if digest(path) != image['sha256']: raise ValueError('Dataset content changed; save a new manifest revision')
                        comparison = {'image_sha256': [i['sha256'] for i in batch], 'resolution': config['resolution'], 'precision': config['precision'], 'geometry': config.get('geometry', {}), 'confidence': config.get('confidence', 0)}
                        plans.append({'id': 'unit-' + str(len(plans)).zfill(4), 'model': spec, 'configuration': config,
                    'configuration_id': config_hash, 'scene_id': scene['id'], 'images': batch, 'references': scene.get('references', {}), 'requested_subset': count,
                                      'evaluation_mode': 'per_image_unfused' if spec['family'] == 'moge2' else 'joint',
                                      'comparison_group': hashlib.sha256(json.dumps(comparison, sort_keys=True).encode()).hexdigest()[:16]})
        if retry_units is not None:
            plans = retry_units
            for unit in plans:
                for image in unit['images']:
                    if digest(allowed_path(self.root, image['path'], ['data', '.cache/vendor/MoGe/example_images'], True)) != image['sha256']: raise ValueError('Retry input content changed')
        total_runs = sum(unit.get('retry_repeats', repeats) + warmups for unit in plans)
        if total_runs > 2048: raise ValueError('Experiment exceeds 2048 runs; split it into explicit experiments')
        key = time.strftime('EXP-%Y%m%d-%H%M%S-', time.gmtime()) + uuid.uuid4().hex[:8]
        output = allowed_path(self.root, body.get('output_directory', 'artifacts/benchmarks'), ['artifacts/benchmarks', 'artifacts/lab-exports']) / key
        output.mkdir(parents=True, exist_ok=False)
        with self.mutex:
            index = read(self.index_path); index[key] = output.relative_to(self.root.resolve()).as_posix(); write(self.index_path, index)
        record = {'id': key, 'name': name, 'description': body.get('description', ''), 'created_utc': now(), 'status': 'queued',
                  'configuration': body, 'repeats': repeats, 'warmups': warmups, 'seed': int(body.get('seed', 42)), 'memory_fraction': fraction,
                  'dataset_id': dataset['id'], 'output_directory': output.relative_to(self.root.resolve()).as_posix(),
                  'total_runs': total_runs, 'completed_units': 0, 'total_units': len(plans), 'progress_percent': 0,
                  'error': None, 'retention': body.get('retention', 'all')}
        write(output / 'experiment.json', record); write(output / 'config.json', body); write(output / 'dataset_manifest.json', dataset); write(output / 'plans.json', plans)
        self.pool.submit(self.execute, key)
        return record

    def launch(self, key, command, log_path, timeout=1800):
        with Path(log_path).open('w', encoding='utf-8') as log:
            proc = subprocess.Popen(command, cwd=self.root, stdout=log, stderr=subprocess.STDOUT,
                                    env={**os.environ, 'CUBLAS_WORKSPACE_CONFIG': ':4096:8', 'MPLBACKEND': 'Agg'})
            self.processes[key] = proc; start = time.monotonic()
            while proc.poll() is None:
                if key in self.cancelled or time.monotonic() - start > timeout:
                    self.terminate(proc); break
                time.sleep(.25)
            self.processes.pop(key, None)
            return proc.returncode

    @staticmethod
    def terminate(proc):
        # Terminate owned process tree: venv's Windows launcher has a Python child.
        if os.name == 'nt':
            subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True)
        else:
            proc.terminate()
        try: proc.wait(timeout=10)
        except subprocess.TimeoutExpired: proc.kill(); proc.wait()

    def execute(self, key):
        output = self.location(key); experiment = self.get(key)
        try:
            source_files = ['ml/reconstruction/lab_adapter.py', 'ml/reconstruction/lab_geometry.py', 'ml/reconstruction/lab_accuracy.py', 'configs/models.json'] + [p.relative_to(self.root).as_posix() for p in (self.root / 'services/api/lab').glob('*.py')]
            write(output / 'source_snapshot.json', {'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=self.root, text=True).strip(),
                  'dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=self.root)),
                  'files_sha256': {p: digest(self.root / p) for p in source_files}})
            self.unload()
            self.update(key, status='running')
            for index, unit in enumerate(read(output / 'plans.json')):
                if key in self.cancelled: break
                directory = output / unit['id']; directory.mkdir(exist_ok=False)
                self.update(key, current_model=unit['model']['id'], current_scene=unit['scene_id'], current_configuration=unit['configuration'], current_unit=unit['id'])
                plan = {**unit, 'directory': str(directory), 'images': [str((self.root / i['path']).resolve()) for i in unit['images']],
                        'warmups': experiment['warmups'], 'repeats': unit.get('retry_repeats', experiment['repeats']), 'seed': experiment['seed'], 'memory_fraction': experiment['memory_fraction']}
                write(directory / 'plan.json', plan)
                with self.gpu_lock:
                    result = self.launch(key, [str(interpreter(self.root, unit['model'])), '-m', 'services.api.lab.gpu_worker', '--plan', str(directory / 'plan.json')], directory / 'runtime.log')
                if key in self.cancelled: break
                if result != 0 and not (directory / 'failure.json').exists():
                    write(directory / 'failure.json', {'status': 'failed', 'error': f'GPU process exited {result}; see runtime.log; settings unchanged'})
                if result == 0:
                    geometry_code = self.launch(key, [str(self.root / ('.venv-da3/Scripts/python.exe' if os.name == 'nt' else '.venv-da3/bin/python')), '-m', 'ml.reconstruction.lab_geometry', '--plan', str(directory / 'plan.json')], directory / 'geometry.log')
                    if geometry_code:
                        for run in directory.glob('run-*'):
                            if not (run / 'geometry.json').exists(): write(run / 'geometry.json', {'status': 'failed', 'error': f'Geometry process exited {geometry_code}; see geometry.log'})
                if (directory / 'loaded.json').exists(): write(output / 'hardware.json', read(directory / 'loaded.json'))
                self.update(key, completed_units=index + 1, progress_percent=round((index + 1) / experiment['total_units'] * 100, 2))
                rows = self.rows(key); save_reports(output, rows, experiment)
                successful = next((r for r in rows if r['unit_id'] == unit['id'] and r['status'] == 'completed' and not r.get('warmup')), None)
                if successful:
                    write(self.directory / 'smoke' / (unit['model']['id'] + '.json'), {'status': 'completed', 'experiment_id': key, 'parameter_count': successful.get('parameter_count'), 'configuration': unit['configuration'], 'views': len(unit['images']), 'measured_run': successful})
                # Retention applied only after exports/statistics are persisted.
                if experiment['retention'] != 'all':
                    for path in directory.glob('run-*/*'):
                        if path.suffix in {'.npz', '.npy', '.png', '.ply'} or (experiment['retention'] == 'metrics' and path.suffix == '.glb'):
                            path.unlink()
            rows = self.rows(key)
            state = 'cancelled' if key in self.cancelled else 'completed_with_failures' if any(r['status'] != 'completed' for r in rows) else 'completed'
            self.update(key, stage='packaging verified outputs')
            save_reports(output, rows, self.get(key))
            partial = output / 'experiment.zip.part'
            final_record = {**self.get(key), 'status': state, 'finished_utc': now()}
            with zipfile.ZipFile(partial, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
                for path in output.rglob('*'):
                    if path.is_file() and path.name not in {'experiment.zip', 'experiment.json'} and path.suffix not in {'.tmp', '.part'}: archive.write(path, path.relative_to(output).as_posix())
                archive.writestr('experiment.json', json.dumps(final_record, indent=2))
            partial.replace(output / 'experiment.zip')
            self.update(key, status=state, finished_utc=final_record['finished_utc'], stage='finished')
        except Exception as error:
            self.update(key, status='failed', error=f'{type(error).__name__}: {error}')
            save_reports(output, self.rows(key), self.get(key))

    def rows(self, key):
        output = self.location(key); experiment = self.get(key); rows = []
        for unit in read(output / 'plans.json'):
            directory = output / unit['id']
            runs = sorted(directory.glob('run-*/inference.json'))
            if not runs and (directory / 'failure.json').exists(): runs = [directory / 'failure.json']
            for path in runs:
                metrics = read(path); geo_path = path.parent / 'geometry.json'; geo = read(geo_path) if geo_path.exists() else {}
                row = {'id': unit['id'] + '-' + path.parent.name, 'unit_id': unit['id'], 'run_id': path.parent.name,
                       'status': metrics['status'], 'model_id': unit['model']['id'], 'checkpoint': unit['model']['checkpoint_revision'],
                       'checkpoint_bytes': unit['model']['checkpoint_size'], 'dataset_id': experiment['dataset_id'], 'configuration_id': unit['configuration_id'], 'scene_id': unit['scene_id'], 'views': len(unit['images']),
                       'evaluation_mode': unit['evaluation_mode'], 'requested_subset': unit['requested_subset'], 'configuration': unit['configuration'],
                       'resolution': unit['configuration']['resolution'], 'precision': unit['configuration']['precision'], 'optimization': unit['configuration'].get('optimization', 'none'),
                       'comparison_group': unit['comparison_group'], 'scale': unit['model']['scale'], 'accuracy': None,
                       'accuracy_reason': 'No executed aligned reference protocol; counts are not accuracy',
                       **{k: v for k, v in metrics.items() if k not in {'status'}}}
                if geo.get('status') == 'failed': row.update(status='failed', error=geo['error'])
                row['accuracy'] = geo.get('accuracy') if geo.get('accuracy', {}).get('evaluated') else None
                row['accuracy_reason'] = geo.get('accuracy', {}).get('reason', 'No executed aligned reference evaluation')
                row['cpu_peak_rss_bytes'] = max(metrics.get('cpu_peak_rss_bytes') or 0, geo.get('cpu_geometry_peak_rss_bytes') or 0) or None
                row.update(inference_seconds=metrics.get('timings_seconds', {}).get('inference'),
                           preprocessing_seconds=metrics.get('timings_seconds', {}).get('preprocessing'),
                           total_seconds=metrics.get('timings_seconds', {}).get('gpu_worker_run', 0) + metrics.get('model_loading_seconds', 0) + metrics.get('checkpoint_verification_seconds', 0) + geo.get('geometry_pipeline_total_seconds', geo.get('geometry_processing_seconds', 0)),
                           geometry_processing_seconds=geo.get('geometry_processing_seconds'), export_seconds=metrics.get('timings_seconds', {}).get('raw_export', 0) + geo.get('export_seconds', 0),
                           geometry=geo, raw_points=geo.get('raw_point_count'), refined_points=geo.get('refined_point_count'),
                           **{k: geo.get('refined', {}).get(k) for k in ['vertices', 'triangles', 'boundary_edges', 'components', 'degenerate_faces']},
                           output_bytes=sum(geo.get('files', {}).values()) if geo else None)
                if row['status'] == 'completed' and not row.get('warmup') and not geo:
                    row['status'] = 'processing_geometry' if experiment['status'] in {'running', 'queued'} else 'failed'
                    row['error'] = 'Geometry stage has not completed; no geometry result claimed'
                rows.append(row)
        return rows

    def cancel(self, key):
        if self.get(key)['status'] not in {'queued', 'running', 'cancelling'}: raise ValueError('Experiment is already terminal')
        self.cancelled.add(key)
        self.update(key, status='cancelling')
        return self.get(key)

    def action(self, model_id, action):
        spec = model_by_id(self.root, model_id)
        if action == 'test':
            return self.create({'name': 'Smoke test ' + spec['name'], 'dataset_id': 'official-indoor', 'scene_ids': ['official-desk'],
                                'subsets': [1 if spec['family'] == 'moge2' else 2], 'configurations': [{'model_id': model_id, 'resolution': spec['resolutions'][0], 'precision': spec['precisions'][0], 'geometry': {}}]})
        key = uuid.uuid4().hex; path = self.directory / 'actions' / key
        path.mkdir(parents=True)
        write(path / 'action.json', {'id': key, 'model_id': model_id, 'action': action, 'status': 'queued'})
        def work():
            write(path / 'action.json', {'id': key, 'model_id': model_id, 'action': action, 'status': 'running'})
            try:
                if action in {'download', 'verify'}:
                    if action == 'download' and spec['family'] in {'da3', 'pi3x'}:
                        code = self.launch('action-' + key, [sys.executable, 'scripts/setup_lab_runtime.py', '--models', model_id], path / 'setup.log', 14400)
                        if code: raise RuntimeError('Runtime preparation failed; inspect setup.log')
                    command = [sys.executable, 'scripts/prepare_lab_models.py', '--models', model_id] + (['--verify-only'] if action == 'verify' else [])
                    code = self.launch('action-' + key, command, path / 'runtime.log', 14400)
                    if code: raise RuntimeError('Model action failed; see installation log and registry error')
                elif action == 'load': self.load(spec, path)
                elif action == 'unload': self.unload()
                else: raise ValueError('Unknown model action')
                write(path / 'action.json', {'id': key, 'model_id': model_id, 'action': action, 'status': 'completed'})
            except Exception as error:
                write(path / 'action.json', {'id': key, 'model_id': model_id, 'action': action, 'status': 'failed', 'error': str(error)})
        (self.io_pool if action in {'download', 'verify'} else self.pool).submit(work)
        return {'id': key, 'kind': 'action'}

    def load(self, spec, directory):
        self.unload()
        if not status(self.root, spec)['runtime_available']: raise ValueError('Model runtime/checkpoint unavailable')
        self.gpu_lock.acquire()
        try:
            plan = {'directory': str(directory), 'model': spec, 'configuration': {'resolution': spec['resolutions'][0], 'precision': spec['precisions'][0]}, 'memory_fraction': .9}
            write(directory / 'plan.json', plan)
            log = (directory / 'runtime.log').open('w', encoding='utf-8')
            proc = subprocess.Popen([str(interpreter(self.root, spec)), '-m', 'services.api.lab.gpu_worker', '--plan', str(directory / 'plan.json'), '--resident'], cwd=self.root, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
            self.resident = {'model_id': spec['id'], 'process': proc, 'directory': directory, 'log': log}
            start = time.monotonic()
            while not (directory / 'loaded.json').exists():
                if proc.poll() is not None or time.monotonic() - start > 300: raise RuntimeError('Model load failed/timed out; see runtime.log')
                time.sleep(.2)
        except Exception:
            if self.resident: self.unload()
            else: self.gpu_lock.release()
            raise

    def unload(self):
        resident, self.resident = self.resident, None
        if resident:
            proc = resident['process']
            try:
                if proc.poll() is None:
                    proc.stdin.write(b'unload\n'); proc.stdin.flush(); proc.stdin.close(); proc.wait(timeout=30)
            except (OSError, subprocess.TimeoutExpired): self.terminate(proc)
            finally:
                cleanup = resident['directory'] / 'cleanup.json'
                self.last_cleanup = read(cleanup) if cleanup.exists() else {'status': 'owned_process_exited', 'allocator_measurement': None}
                resident['log'].close(); self.gpu_lock.release()

    def runtime(self):
        if self.resident and self.resident['process'].poll() is None:
            return {'status': 'loaded', 'model_id': self.resident['model_id'], 'measurement': read(self.resident['directory'] / 'loaded.json')}
        return {'status': 'unloaded', 'last_cleanup': self.last_cleanup, 'note': 'Benchmark models are released after each configuration process'}

    def close(self):
        self.unload()
        for key, proc in list(self.processes.items()): self.cancelled.add(key); self.terminate(proc)
        self.pool.shutdown(wait=True, cancel_futures=True); self.io_pool.shutdown(wait=True, cancel_futures=True)
