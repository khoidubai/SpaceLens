"""Download audited MVInpainter files, verify SHA256 and safely extract a copy."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import zipfile

SOURCE = Path(__file__).resolve().parents[1]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def prepare(root):
    config = json.loads((SOURCE / 'configs/mvinpainter.json').read_text())
    target = root / config['checkpoint_local']
    target.mkdir(parents=True, exist_ok=True)
    verified = []
    for record in config['files']:
        name, size = record['path'], record['size']
        expected = record['lfs']['sha256']
        path = target / name
        url = f"https://huggingface.co/{config['weights_repository']}/resolve/{config['weights_revision']}/{name}"
        if not path.exists() or sha(path) != expected:
            parts = root / '.cache/downloads/mvinpainter' / name
            parts.mkdir(parents=True, exist_ok=True)
            step = 16 * 1024 * 1024

            def chunk(index):
                start, end = index * step, min((index + 1) * step, size) - 1
                output = parts / f'{index:05d}.part'
                if not output.exists() or output.stat().st_size != end - start + 1:
                    subprocess.run(['curl.exe' if sys.platform == 'win32' else 'curl', '--silent', '--show-error',
                        '--fail', '--location', '--retry', '3', '--max-time', '600', '--range', f'{start}-{end}',
                        '--output', str(output), url + f'?part={index}'], check=True)
                if output.stat().st_size != end - start + 1:
                    raise ValueError('Server returned wrong byte range')
                return output

            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                futures = [pool.submit(chunk, i) for i in range((size + step - 1) // step)]
                paths = []
                for i, future in enumerate(futures):
                    paths.append(future.result())
                    if i % 16 == 0:
                        print(name, 'verified chunks', i + 1, '/', len(futures), flush=True)
            partial = path.with_suffix(path.suffix + '.part')
            with partial.open('wb') as stream:
                for part in paths:
                    with part.open('rb') as source:
                        shutil.copyfileobj(source, stream, 8 * 1024 * 1024)
            if sha(partial) != expected:
                raise ValueError('Checkpoint digest mismatch')
            partial.replace(path)
        print(name, 'SHA256 VERIFIED', flush=True)
        verified.append({'path': name, 'sha256': expected, 'size_bytes': path.stat().st_size})
        if name.endswith('.zip'):
            destination = target / 'extracted'
            destination.mkdir(exist_ok=True)
            with zipfile.ZipFile(path) as archive:
                for entry in archive.infolist():
                    location = (destination / entry.filename).resolve()
                    if not location.is_relative_to(destination.resolve()) or entry.is_dir():
                        if entry.is_dir():
                            continue
                        raise ValueError('Unsafe archive path')
                    location.parent.mkdir(parents=True, exist_ok=True)
                    if not location.exists() or location.stat().st_size != entry.file_size:
                        with archive.open(entry) as reader, location.open('wb') as writer:
                            shutil.copyfileobj(reader, writer, 8 * 1024 * 1024)
                if archive.testzip():
                    raise ValueError('Checkpoint archive CRC error')
                print('archive files:', [i.filename for i in archive.infolist()], flush=True)
                for entry in archive.infolist():
                    if not entry.is_dir():
                        location = destination / entry.filename
                        verified.append({'path': str(location.relative_to(target)).replace('\\', '/'),
                            'sha256': sha(location), 'size_bytes': location.stat().st_size})
    (target / 'verified-files.json').write_text(json.dumps({'source_revision': config['source_revision'],
        'weights_revision': config['weights_revision'], 'files': verified}, indent=2) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root', required=True, type=Path)
    prepare(p.parse_args().data_root.resolve())
