"""RAFT-only registry imports for native Windows; no changes to model arithmetic."""
import hashlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import shutil
import sys


def prepare(root):
    if importlib.metadata.version('mmflow') != '0.5.2':
        raise ValueError('This narrow import adaptation requires MMFlow0.5.2')
    package = Path(importlib.util.find_spec('mmflow').submodule_search_locations[0])
    target = root / '.cache/mvinpainter-compat/mmflow-0.5.2/mmflow'
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError('Compatibility source must stay inside data root')
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(package, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    # The other architectures eagerly import compiled DeformConv/Correlation.
    # RAFT uses the original pure-PyTorch CorrLookup; unavailable operators are
    # not registered, so accidentally requesting one fails instead of faking flow.
    changes = {
        'models/__init__.py': 'from .builder import build_flow_estimator\nfrom .encoders import RAFTEncoder\nfrom .losses import SequenceLoss\nfrom .decoders import RAFTDecoder\nfrom .flow_estimators import RAFT\n',
        'models/encoders/__init__.py': 'from .raft_encoder import RAFTEncoder\n',
        'models/decoders/__init__.py': 'from .raft_decoder import RAFTDecoder\n',
        'models/flow_estimators/__init__.py': 'from .raft import RAFT\n',
    }
    builder = (package / 'ops/builder.py').read_text()
    builder = builder.replace('from mmcv.ops import Correlation\n', '').replace('OPERATORS.register_module(module=Correlation)\n', '')
    changes['ops/builder.py'] = builder.removeprefix('# Copyright (c) OpenMMLab. All rights reserved.\n')
    manifest = []
    for name, content in changes.items():
        original = (package / name).read_bytes()
        modified = '# Copyright (c) OpenMMLab. All rights reserved.\n' + content
        (target / name).write_text(modified, encoding='utf-8', newline='\n')
        manifest.append({'path': name, 'original_sha256': hashlib.sha256(original).hexdigest(),
            'modified_sha256': hashlib.sha256(modified.encode()).hexdigest()})
    (target.parent / 'adaptation.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
    sys.path.insert(0, str(target.parent))
    return manifest
