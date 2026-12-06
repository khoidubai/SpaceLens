"""Download/verify registry checkpoints from pinned official URLs with real progress."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def prepare(model, verify_only=False):
    target = ROOT / model['checkpoint_path']
    state_dir = ROOT / 'artifacts/lab/model-state'
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path = state_dir / (model['id'] + '.json')
    def state(**values):
        temporary = state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(values, indent=2) + '\n', encoding='utf-8')
        for attempt in range(8):
            try:
                temporary.replace(state_path)
                break
            except PermissionError:
                if attempt == 7:
                    raise
                time.sleep(.05 * (attempt + 1))
    try:
        if not target.exists() and not verify_only:
            target.parent.mkdir(parents=True, exist_ok=True)
            filename = target.name
            prefix = f"https://huggingface.co/{model['checkpoint_repository']}/resolve/{model['checkpoint_revision']}/"
            # Validate actual access before scheduling binary ranges (including gated errors).
            with urllib.request.urlopen(urllib.request.Request(prefix + filename, method='HEAD'), timeout=40) as response:
                if response.status != 200:
                    raise RuntimeError(f'Checkpoint HTTP {response.status}')
            parts = ROOT / '.cache/downloads' / model['id']
            parts.mkdir(parents=True, exist_ok=True)
            size, step = model['checkpoint_size'], 16 * 1024 * 1024
            completed = {}
            def chunk(index):
                start, end = index * step, min((index + 1) * step, size) - 1
                p = parts / f'{index:05d}.part'
                if not p.exists() or p.stat().st_size != end - start + 1:
                    subprocess.run(['curl.exe' if sys.platform == 'win32' else 'curl', '--silent', '--show-error', '--fail', '--location', '--retry', '3', '--max-time', '600', '--range', f'{start}-{end}', '--output', str(p), prefix + filename + f'?part={index}'], check=True)
                if p.stat().st_size != end - start + 1:
                    raise ValueError('Server did not honor byte range')
                return index, p
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                for index, path in pool.map(chunk, range((size + step - 1) // step)):
                    completed[index] = path
                    state(status='downloading', downloaded_bytes=sum(p.stat().st_size for p in parts.glob('*.part')), total_bytes=size)
                    print(model['id'], len(completed), 'chunks verified for length', flush=True)
            partial = target.with_suffix(target.suffix + '.part')
            with partial.open('wb') as output:
                for index in sorted(completed):
                    with completed[index].open('rb') as source:
                        for block in iter(lambda: source.read(8 * 1024 * 1024), b''):
                            output.write(block)
            state(status='verifying', downloaded_bytes=size, total_bytes=size)
            if sha256(partial) != model['checkpoint_sha256']:
                raise ValueError('Official checkpoint SHA-256 mismatch; partial preserved for diagnosis')
            partial.replace(target)
            for path in completed.values():
                path.unlink()
        if not verify_only and model['family'] in {'da3', 'pi3x'} and not (target.parent / 'config.json').exists():
            prefix = f"https://huggingface.co/{model['checkpoint_repository']}/resolve/{model['checkpoint_revision']}/"
            with urllib.request.urlopen(prefix + 'config.json', timeout=40) as response:
                (target.parent / 'config.json').write_bytes(response.read())
        if sha256(target) != model['checkpoint_sha256']:
            raise ValueError('Checkpoint SHA-256 mismatch')
        state(status='verified', sha256=model['checkpoint_sha256'], size_bytes=target.stat().st_size,
              mtime_ns=target.stat().st_mtime_ns, verified_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        print(model['id'], 'SHA256 VERIFIED', flush=True)
    except Exception as error:
        state(status='failed', error=f'{type(error).__name__}: {error}')
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--models', nargs='+', required=True)
    p.add_argument('--verify-only', action='store_true')
    args = p.parse_args()
    catalogue = json.loads((ROOT / 'configs/models.json').read_text(encoding='utf-8'))
    for key in args.models:
        model = next(row for row in catalogue['models'] if row['id'] == key)
        prepare(model, args.verify_only)
