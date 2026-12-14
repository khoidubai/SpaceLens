"""Run real isolated pretrained defurnishing against immutable existing artifacts."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import traceback
import zipfile

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE))
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')


def write(path, record):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(record, indent=2, allow_nan=False) + '\n', encoding='utf-8', newline='\n')
    temp.replace(path)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load_views(source):
    import numpy as np
    from PIL import Image
    directories = sorted((source / 'views').glob('[0-9][0-9]')) if (source / 'views').exists() else [source]
    if not 1 <= len(directories) <= 4:
        raise ValueError('Only1-4 actual reconstructed views supported')
    views = []
    for directory in directories:
        camera = json.loads((directory / 'camera.json').read_text())
        if camera.get('scale_source') not in {'learned_metric_prior_uncalibrated'}:
            raise ValueError('Unsupported/ambiguous source scale')
        image = Image.open(directory / 'input_rgb.png').convert('RGB')
        depth = np.load(directory / 'depth.npy', allow_pickle=False)
        points = np.load(directory / 'pointmap.npy', allow_pickle=False)
        valid = np.load(directory / 'geometry_mask.npy', allow_pickle=False).astype(bool)
        if depth.shape != valid.shape or points.shape != (*depth.shape, 3) or image.size != depth.shape[::-1]:
            raise ValueError('Source camera/image/geometry shape mismatch')
        if not np.allclose(points[..., 2][valid], depth[valid], rtol=1e-4, atol=1e-5):
            raise ValueError('Source depth/point coordinates disagree')
        views.append({'directory': directory, 'image': image, 'depth': depth, 'points': points,
            'valid': valid, 'intrinsics': np.array(camera['intrinsics_pixels']),
            'pose': np.array(camera['extrinsics']['camera_to_local'])})
    return views


def execute(args):
    start = time.perf_counter()
    import numpy as np
    from PIL import Image
    import psutil
    import torch
    from ml.defurnishing.models import segment, inpaint, release
    from ml.defurnishing.geometry import reconcile_masks, fit_planes, complete_view, share_texture, export_scene
    from services.api.lab.common import gpu_lease

    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        raise FileExistsError('Use a new output directory; raw and previous results are immutable')
    output.mkdir(parents=True, exist_ok=True)
    config_path = args.config or SOURCE / 'configs/defurnishing.json'
    config = json.loads(config_path.read_text())
    report = {'schema_version': 'spacelens.defurnishing-run/1.0', 'status': 'running',
        'started_utc': datetime.now(timezone.utc).isoformat(), 'source_run_id': args.source_run_id,
        'profile': config['profile'], 'config_sha256': digest(config_path), 'stages': [],
        'accuracy': {'ground_truth_available': False, 'value': None},
        'software': {key: importlib.metadata.version(key) for key in ['torch', 'transformers', 'diffusers', 'numpy']}}
    stop = threading.Event()
    samples = {'gpu_board_peak_used_bytes': None, 'worker_peak_rss_bytes': 0, 'board_sample_count': 0}

    def monitor():
        process = psutil.Process()
        while not stop.is_set():
            samples['worker_peak_rss_bytes'] = max(samples['worker_peak_rss_bytes'], process.memory_info().rss)
            try:
                value = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used',
                    '--format=csv,noheader,nounits'], text=True, timeout=5,
                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                used = int(value.strip().splitlines()[0]) * 1024 ** 2
                samples['gpu_board_peak_used_bytes'] = max(samples['gpu_board_peak_used_bytes'] or 0, used)
                samples['board_sample_count'] += 1
            except (OSError, ValueError, subprocess.SubprocessError):
                pass
            stop.wait(.5)

    def update(stage):
        write(output / 'progress.json', {'stage': stage, 'elapsed_seconds': time.perf_counter() - start})
        print(stage, flush=True)

    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    try:
        with gpu_lease(args.data_root):
            report['queue_and_import_seconds'] = time.perf_counter() - start
            if not torch.cuda.is_available():
                raise RuntimeError('CUDA is required; no CPU fallback')
            report['gpu'] = torch.cuda.get_device_name()
            views = load_views(args.source.resolve())
            report['input_artifact_sha256'] = [{name: digest(view['directory'] / name)
                for name in ['input_rgb.png', 'depth.npy', 'pointmap.npy', 'geometry_mask.npy', 'camera.json']} for view in views]
            labels = segment(args.data_root, config, views, report['stages'], update)
            reconcile_masks(views)
            for index, view in enumerate(views):
                directory = output / 'views' / f'{index:02d}'
                directory.mkdir(parents=True)
                Image.fromarray(view['semantic']).save(directory / 'semantics.png')
                Image.fromarray((view['mask'] * 255).astype(np.uint8)).save(directory / 'furniture-mask.png')
                overlay = np.array(view['image']).copy()
                overlay[view['mask']] = (.35 * overlay[view['mask']] + .65 * np.array([245, 100, 90])).astype(np.uint8)
                Image.fromarray(overlay).save(directory / 'mask-overlay.png')
                view['image'].save(directory / 'source-rgb.png')
                write(directory / 'detections.json', view['detections'])
            report['view_count'] = len(views)
            if args.masks_only:
                report.update(status='masks_only', furniture_pixels=[int(v['mask'].sum()) for v in views])
                return report
            update('Fitting visible architecture and bounded hidden-plane hypotheses')
            tick = time.perf_counter()
            planes = fit_planes(views, labels, config['profile'])
            report['planes'] = planes
            if not planes:
                raise ValueError('No supported architectural plane; empty3D completion rejected')
            report['geometry_support'] = [complete_view(view, planes) for view in views]
            report['structural_completion_seconds'] = time.perf_counter() - tick
            for index, view in enumerate(views):
                directory = output / 'views' / f'{index:02d}'
                Image.fromarray(view['edges']).save(directory / 'structure-edges.png')
                Image.fromarray((view['inferred'] * 255).astype(np.uint8)).save(directory / 'inferred-mask.png')
            inpaint(args.data_root, config, views, report['stages'], update)
            tick = time.perf_counter()
            share_texture(views)
            update('Exporting actual textured empty-scene geometry')
            for index, view in enumerate(views):
                directory = output / 'views' / f'{index:02d}'
                Image.fromarray(view['clean_rgb']).save(directory / 'empty-rgb.png')
                np.save(directory / 'completed-depth.npy', view['clean_depth'])
                np.save(directory / 'completed-valid.npy', view['clean_valid'])
                np.save(directory / 'inferred.npy', view['inferred'])
            report['geometry'] = export_scene(views, output, config['profile']['mesh_stride'])
            report['texture_reprojected_pixels'] = [v['reprojected_texture_pixels'] for v in views]
            report['geometry_and_texture_export_seconds'] = time.perf_counter() - tick
            room = {'schema_version': 'spacelens.defurnished-room/1.0', 'source_run_id': args.source_run_id,
                'status': 'experimental_partial', 'units': 'meter', 'scale_calibrated': False,
                'scale_source': 'learned_metric_prior_uncalibrated',
                'dimensions': {'width': None, 'length': None, 'height': None, 'wall_thickness': None},
                'architectural_planes': planes, 'support_per_view': report['geometry_support'],
                'geometry_provenance': {'preserved': 'original model-predicted surfaces outside furniture masks',
                    'inferred': 'bounded semantic plane intersection behind furniture; not measured'},
                'appearance_provenance': 'masked SD1.5+ControlNet predictions, original pixels retained outside mask; depth-checked previous-view reprojection',
                'complete_room_verified': False, 'furniture_removal_quality_verified': False,
                'limitations': ['Hidden dimensions unknown; no complete-room or calibrated accuracy claim',
                    'Semantic errors, residual furniture, holes, missing views and texture seams require review',
                    'Door/window/column labels unverified; arbitrary unseen room boundaries are not synthesized',
                    'Per-view surfaces may overlap; no watertight global mesh guarantee'],
                'geometry': report['geometry']}
            write(output / 'room.json', room)
            report['status'] = 'completed_experimental_partial'
            report['post_unload_allocated_bytes'] = torch.cuda.memory_allocated()
            report['post_unload_reserved_bytes'] = torch.cuda.memory_reserved()
    except Exception as error:
        report.update(status='failed', error=type(error).__name__ + ': ' + str(error))
        traceback.print_exc()
        raise
    finally:
        stop.set()
        thread.join(timeout=6)
        report.update(samples, total_processing_seconds=time.perf_counter() - start,
            timing_scope='Worker imports, GPU queue, hash verification, loading, inference, completion and exports; excludes original reconstruction and final ZIP writing',
            board_memory_scope='Sampled whole GPU incl desktop/background; not isolated PyTorch allocation')
        write(output / 'metrics.json', report)
    if report['status'].startswith('completed'):
        with zipfile.ZipFile(output / 'results.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(output.rglob('*')):
                if path.is_file() and path.name not in {'results.zip', 'progress.json'}:
                    archive.write(path, path.relative_to(output))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--source', type=Path, required=True, help='Existing completed full reconstruction directory')
    parser.add_argument('--source-run-id', default='explicit-cli-source')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--masks-only', action='store_true')
    parser.add_argument('--config', type=Path, help='Explicit separately named pilot config; never automatic OOM fallback')
    arguments = parser.parse_args()
    try:
        record = execute(arguments)
        print(json.dumps({'status': record['status'], 'total_processing_seconds': record['total_processing_seconds']}, indent=2))
    except Exception:
        sys.exit(1)
