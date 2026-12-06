"""Isolated sequential GPU process; repeat measurements share one loaded model."""
import argparse
import gc
import importlib.metadata
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

from .common import ROOT, digest, gpu_lease, read, write


def execute(plan_path, resident=False):
    import numpy as np
    import torch
    from ml.reconstruction.lab_adapter import LabAdapter
    from .resources import Telemetry
    plan = read(plan_path)
    directory = Path(plan['directory'])
    spec, config = plan['model'], plan['configuration']
    torch.manual_seed(plan.get('seed', 42)); np.random.seed(plan.get('seed', 42))
    torch.cuda.set_per_process_memory_fraction(float(plan.get('memory_fraction', .9)))
    start = time.perf_counter()
    checkpoint = ROOT / spec['checkpoint_path']
    if digest(checkpoint) != spec['checkpoint_sha256']:
        raise ValueError('Checkpoint SHA256 mismatch')
    verify_seconds = time.perf_counter() - start
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    adapter = LabAdapter(ROOT, spec, config)
    load_seconds = time.perf_counter() - start
    write(directory / 'loaded.json', {'status': 'loaded', 'pid': os.getpid(), 'parameter_count': adapter.parameter_count,
          'model_loading_seconds': load_seconds, 'checkpoint_verification_seconds': verify_seconds,
          'gpu_allocated_bytes': torch.cuda.memory_allocated(), 'gpu': torch.cuda.get_device_name(),
          'gpu_total_memory_bytes': torch.cuda.get_device_properties(0).total_memory,
          'python': sys.version, 'platform': sys.platform, 'cpu_count': os.cpu_count()})
    if resident:
        sys.stdin.readline()  # Parent sends unload/EOF; no model left as an orphan.
        write(directory / 'cleanup.json', adapter.close())
        return
    try:
        for index in range(plan['warmups'] + plan['repeats']):
            directory_run = directory / f'run-{index:03d}'
            directory_run.mkdir(parents=True, exist_ok=False)
            write(directory / 'progress.json', {'stage': 'inference', 'repeat': index, 'total': plan['warmups'] + plan['repeats']})
            torch.cuda.reset_peak_memory_stats()
            started = time.perf_counter()
            telemetry = Telemetry()
            try:
                views, timings = adapter.predict([Path(path) for path in plan['images']])
                export_start = time.perf_counter()
                for i, view in enumerate(views):
                    np.savez(directory_run / f'view-{i:02d}.npz', **view)
                export_seconds = time.perf_counter() - export_start
                metrics = {'status': 'completed', 'repeat': index, 'warmup': index < plan['warmups'],
                           'start_type': 'cold' if index == 0 else 'warm', 'parameter_count': adapter.parameter_count,
                           'model_loading_seconds': load_seconds if index == 0 else 0,
                           'checkpoint_verification_seconds': verify_seconds if index == 0 else 0,
                           'timings_seconds': {**timings, 'raw_export': export_seconds, 'gpu_worker_run': time.perf_counter() - started},
                           'gpu_peak_allocated_bytes': torch.cuda.max_memory_allocated(), 'gpu_peak_reserved_bytes': torch.cuda.max_memory_reserved(),
                           'gpu': torch.cuda.get_device_name(), 'cuda_runtime': torch.version.cuda,
                           'versions': {name: importlib.metadata.version(name) for name in ['torch', 'torchvision', 'numpy']},
                           'actual_shapes': [list(view['depth'].shape) for view in views],
                           'accuracy': {'evaluated': False, 'reason': 'No aligned ground-truth evaluation for this run'}}
                del views
            except Exception as error:
                traceback.print_exc()
                metrics = {'status': 'failed', 'warmup': index < plan['warmups'], 'repeat': index,
                           'error': f'{type(error).__name__}: {error}', 'oom': isinstance(error, torch.cuda.OutOfMemoryError),
                           'gpu_peak_allocated_bytes': torch.cuda.max_memory_allocated(), 'gpu_peak_reserved_bytes': torch.cuda.max_memory_reserved(),
                           'elapsed_seconds_until_failure': time.perf_counter() - started}
                gc.collect(); torch.cuda.empty_cache()
            metrics.update(telemetry.close())
            write(directory_run / 'inference.json', metrics)
            write(directory / 'progress.json', {'stage': 'completed_run', 'repeat': index + 1, 'total': plan['warmups'] + plan['repeats']})
    finally:
        write(directory / 'cleanup.json', adapter.close())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--plan', type=Path, required=True); p.add_argument('--resident', action='store_true')
    args = p.parse_args()
    try:
        with gpu_lease():
            execute(args.plan, args.resident)
    except Exception as error:
        traceback.print_exc()
        failure = {'status': 'failed', 'error': f'{type(error).__name__}: {error}'}
        torch = sys.modules.get('torch')
        if torch and torch.cuda.is_initialized():
            failure.update(oom=isinstance(error, torch.cuda.OutOfMemoryError), gpu_peak_allocated_bytes=torch.cuda.max_memory_allocated(), gpu_peak_reserved_bytes=torch.cuda.max_memory_reserved())
        write(Path(read(args.plan)['directory']) / 'failure.json', failure)
        raise SystemExit(1)
