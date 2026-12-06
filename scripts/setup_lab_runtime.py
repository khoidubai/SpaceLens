"""Prepare pinned official sources and isolated Windows CUDA lab environments."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SPARSE = {'da3': ['src', 'pyproject.toml', 'README.md', 'LICENSE'],
          'pi3x': ['pi3', 'example_mm.py', 'requirements.txt', 'README.md', 'LICENSE']}


def setup(model, source_only=False):
    if model['family'] not in SPARSE: raise ValueError('Use existing baseline setup guides; this installer supports DA3/Pi3X')
    source = ROOT / model['source_dir']
    if not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['git', 'clone', '--filter=blob:none', '--no-checkout', '--sparse', model['repository'], str(source)], check=True)
        subprocess.run(['git', '-C', str(source), 'sparse-checkout', 'set', '--no-cone', *SPARSE[model['family']]], check=True)
        subprocess.run(['git', '-C', str(source), 'checkout', '--detach', model['source_revision']], check=True)
    head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    if head != model['source_revision']: raise ValueError('Existing vendor revision differs; inspect without overwriting')
    changes = subprocess.check_output(['git', '-C', str(source), 'status', '--porcelain'], text=True).splitlines()
    if any('__pycache__/' not in line and not line.endswith('.pyc') for line in changes): raise ValueError('Vendor tree is modified; inspect without discarding changes')
    print(model['id'], 'pinned source verified', head, flush=True)
    if source_only: return
    if os.name != 'nt': raise ValueError('Only Windows CUDA lock validated; use --source-only on macOS, do not install this lock there')
    environment = ROOT / model['environment']; python = environment / 'Scripts/python.exe'
    if not python.exists():
        if environment.exists(): raise ValueError('Incomplete existing environment; inspect manually')
        subprocess.run([sys.executable, '-m', 'venv', str(environment)], check=True)
        lock = ROOT / 'environments/windows' / model['family'] / 'requirements.lock'
        subprocess.run([str(python), '-m', 'pip', 'install', '-r', str(lock)], check=True)
    subprocess.run([str(python), '-m', 'pip', 'check'], check=True)
    print(model['id'], 'runtime ready; existing environments are not upgraded', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', nargs='+', default=['da3-small', 'da3-base', 'da3-large', 'pi3x'])
    parser.add_argument('--source-only', action='store_true')
    args = parser.parse_args()
    models = json.loads((ROOT / 'configs/models.json').read_text(encoding='utf-8'))['models']
    for key in args.models: setup(next(m for m in models if m['id'] == key), args.source_only)
