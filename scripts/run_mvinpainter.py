"""Measured isolated MVInpainter pilot on genuine views, no app or1A changes."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import traceback

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE))
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')


def write(path, data):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf-8', newline='\n')
    temp.replace(path)


def case_inputs(root, case, reverse, frame_count=4):
    if case == 'desk':
        previous = root / 'artifacts/phase1b/defurnish-pilots/desk-full-001/views'
        order = [1, 0] if reverse else [0, 1]
        views = [previous / f'{index:02d}' for index in order]
        return [v / 'source-rgb.png' for v in views], [v / 'furniture-mask.png' for v in views], views[0] / 'empty-rgb.png', order
    if reverse:
        raise ValueError('Reverse pilot is defined for the matched Desk pair only')
    directory = root / '.cache/vendor/MVInpainter/demo/removal/room'
    images = sorted((directory / 'images').glob('*'))
    # Author-provided distinct viewpoints, not duplicated or invented views.
    if frame_count not in {4, 8}:
        raise ValueError('Official sample profiles are explicit4/8 genuine views')
    indices = [0, 6, 12, 18] if frame_count == 4 else [0, 3, 6, 9, 12, 15, 18, 21]
    selected = [images[i] for i in indices]
    masks = [directory / 'masks' / image.name for image in selected]
    references = sorted((directory / 'inpainted').glob('*'))
    if not references:
        raise FileNotFoundError('Official edited reference missing')
    return selected, masks, references[0], indices


def run(args):
    start = time.perf_counter()
    import psutil
    import torch
    from services.api.lab.common import gpu_lease
    from ml.defurnishing.mvinpainter import digest, infer
    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        raise FileExistsError('Use a fresh run directory')
    output.mkdir(parents=True, exist_ok=True)
    path = args.config or SOURCE / 'configs/mvinpainter.json'
    config = json.loads(path.read_text())
    images, masks, reference, order = case_inputs(args.data_root, args.case, args.reverse, config['profile']['frame_count'])
    report = {'schema_version': 'spacelens.mvinpainter-run/1.0', 'status': 'running',
        'started_utc': datetime.now(timezone.utc).isoformat(), 'case': args.case, 'view_order': order,
        'config_sha256': digest(path), 'profile': config['profile'], 'reverse': args.reverse,
        'source_revision': config['source_revision'], 'weights_revision': config['weights_revision'],
        'stages': [], 'accuracy': {'ground_truth_available': False, 'value': None},
        'scope': 'Multi-view appearance inference; reference is fixed. No new geometry inference or calibrated room dimensions.',
        'software': {key: importlib.metadata.version(key) for key in ['torch', 'diffusers', 'transformers', 'peft', 'mmflow', 'mmcv']}}
    stop = threading.Event()
    samples = {'worker_peak_rss_bytes': 0, 'sampled_board_peak_used_bytes': None, 'board_sample_count': 0}

    def monitor():
        process = psutil.Process()
        while not stop.is_set():
            samples['worker_peak_rss_bytes'] = max(samples['worker_peak_rss_bytes'], process.memory_info().rss)
            try:
                text = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'],
                    text=True, timeout=5, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                value = int(text.strip().splitlines()[0]) * 1024 ** 2
                samples['sampled_board_peak_used_bytes'] = max(samples['sampled_board_peak_used_bytes'] or 0, value)
                samples['board_sample_count'] += 1
            except (OSError, ValueError, subprocess.SubprocessError):
                pass
            stop.wait(.5)

    def update(stage):
        print(stage, flush=True)
        write(output / 'progress.json', {'stage': stage, 'elapsed_seconds': time.perf_counter() - start})

    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    try:
        with gpu_lease(args.data_root):
            if not torch.cuda.is_available():
                raise RuntimeError('No CUDA; no fake or CPU replacement inference')
            report['gpu'] = torch.cuda.get_device_name()
            report['source_inputs'] = [str(p.relative_to(args.data_root)).replace('\\', '/') for p in images]
            report['masks'] = [str(p.relative_to(args.data_root)).replace('\\', '/') for p in masks]
            report['reference'] = str(reference.relative_to(args.data_root)).replace('\\', '/')
            infer(args.data_root, config, images, masks, reference, output, report, update)
            report['status'] = 'completed_appearance_pilot'
    except Exception as error:
        report.update(status='failed', error=type(error).__name__ + ': ' + str(error))
        traceback.print_exc()
        raise
    finally:
        stop.set(); thread.join(timeout=6)
        report.update(samples, total_worker_seconds=time.perf_counter() - start,
            timing_scope='Process imports,model/checkpoint verification+loading,optical flow,inpainting,image exports; excludes prior reconstruction/segmentation/reference generation and comparison/GLB export',
            board_scope='Whole GPU incl desktop/background;0.5s sampling plus query overhead')
        write(output / 'metrics.json', report)
    print(json.dumps({'status': report['status'], 'total_worker_seconds': report['total_worker_seconds']}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--case', choices=['desk', 'official-room'], default='desk')
    p.add_argument('--reverse', action='store_true')
    p.add_argument('--config', type=Path)
    try:
        run(p.parse_args())
    except Exception:
        sys.exit(1)
