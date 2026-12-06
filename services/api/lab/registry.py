"""Versioned model facts separated from observed installation/runtime state."""
import os
from pathlib import Path
from .common import read


def interpreter(root, model):
    return Path(root) / model['environment'] / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


def catalogue(root):
    return read(Path(root) / 'configs/models.json')['models']


def model_by_id(root, key):
    return next((row for row in catalogue(root) if row['id'] == key), None) or (_ for _ in ()).throw(ValueError('Unknown model ID'))


def status(root, model):
    root = Path(root)
    checkpoint = root / model['checkpoint_path']
    path = root / 'artifacts/lab/model-state' / (model['id'] + '.json')
    observed = read(path) if path.exists() else {}
    verified = (checkpoint.exists() and observed.get('status') == 'verified'
                and observed.get('sha256') == model['checkpoint_sha256']
                and observed.get('mtime_ns') == checkpoint.stat().st_mtime_ns
                and observed.get('size_bytes') == checkpoint.stat().st_size)
    smoke_path = root / 'artifacts/lab/smoke' / (model['id'] + '.json')
    smoke = read(smoke_path) if smoke_path.exists() else None
    return {**model, 'installed': interpreter(root, model).is_file(), 'checkpoint_present': checkpoint.exists(),
            'checkpoint_verified': verified, 'installation_state': observed,
            'runtime_available': verified and interpreter(root, model).is_file() and model['adapter'] == 'implemented',
            'smoke_test': smoke, 'hardware_compatibility': 'measured_success' if smoke and smoke.get('status') == 'completed' else 'blocked_access' if model.get('access_blocker') else 'not_yet_measured',
            'parameter_count': (smoke or {}).get('parameter_count', model.get('parameter_count'))}


def validate_config(model, config, views):
    if model['adapter'] != 'implemented':
        raise ValueError(model.get('access_blocker') or 'Adapter not implemented/validated')
    if not model['min_views'] <= views <= model['max_views']:
        raise ValueError('Unsupported image count for this model')
    if config.get('resolution') not in model['resolutions'] or config.get('precision') not in model['precisions']:
        raise ValueError('Unsupported explicit resolution/precision')
    if not 0 <= float(config.get('confidence', 0)) <= 1:
        raise ValueError('Confidence must be a per-view quantile from 0 to 1')
    if config.get('confidence', 0) and 'confidence' not in model['outputs']:
        raise ValueError('This model does not provide confidence; threshold cannot be applied')
    if config.get('optimization', 'none') not in {'none', 'loop-map-v1'}:
        raise ValueError('Unsupported optimization configuration')
    if config.get('optimization') == 'loop-map-v1' and model['id'] != 'mapanything':
        raise ValueError('This validated LoopVGGT profile supports MapAnything only')
    if config.get('optimization') == 'loop-map-v1':
        raise ValueError('Official LoopVGGT compatibility guard failed for available Apache V1 checkpoint; profile disabled, see registry evidence')
