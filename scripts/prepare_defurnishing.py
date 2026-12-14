"""Fetch only pinned approved model files and verify every payload before use."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import urllib.request

SOURCE = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def prepare(root, verify_only=False):
    config = json.loads((SOURCE / 'configs/defurnishing.json').read_text())
    manifests = []
    for key, model in config['models'].items():
        target = root / model['local_path']
        manifest = target / 'verified-files.json'
        if verify_only:
            record = json.loads(manifest.read_text())
            if record['revision'] != model['revision']:
                raise ValueError('Model manifest revision mismatch')
            for item in record['files']:
                if digest(target / item['path']) != item['sha256']:
                    raise ValueError('Model file hash mismatch: ' + key + '/' + item['path'])
            manifests.append(record)
            continue
        target.mkdir(parents=True, exist_ok=True)
        url = f"https://huggingface.co/api/models/{model['repository']}/revision/{model['revision']}?blobs=true"
        with urllib.request.urlopen(url, timeout=60) as response:
            listing = json.load(response)
        if listing['sha'] != model['revision']:
            raise ValueError('Hub returned unexpected revision')
        records = []
        for item in listing['siblings']:
            name = item['rfilename']
            if key in {'dino', 'sam'}:
                wanted = name == 'model.safetensors' or name.endswith(('.json', '.txt', '.md'))
            elif key == 'semantic':
                wanted = name == 'pytorch_model.bin' or name.endswith(('.json', '.txt', '.md'))
            else:
                wanted = name.endswith(('.json', '.txt', '.md', '.fp16.safetensors'))
            if not wanted:
                continue
            path = target / name
            if not path.resolve().is_relative_to(target.resolve()):
                raise ValueError('Nonlocal model file path')
            path.parent.mkdir(parents=True, exist_ok=True)
            prefix = f"https://huggingface.co/{model['repository']}/resolve/{model['revision']}/{name}"
            expected = (item.get('lfs') or {}).get('sha256')
            size = item['size']
            valid = path.exists() and path.stat().st_size == size and (not expected or digest(path) == expected)
            if not valid:
                partial = path.with_suffix(path.suffix + '.part')
                if size > 32 * 1024 * 1024:
                    parts = root / '.cache/downloads/defurnishing' / key / name.replace('/', '_')
                    parts.mkdir(parents=True, exist_ok=True)
                    step = 16 * 1024 * 1024

                    def chunk(index):
                        start, end = index * step, min((index + 1) * step, size) - 1
                        output = parts / f'{index:05d}.part'
                        if not output.exists() or output.stat().st_size != end - start + 1:
                            subprocess.run(['curl.exe' if sys.platform == 'win32' else 'curl',
                                '--silent', '--show-error', '--fail', '--location', '--retry', '3',
                                '--max-time', '600', '--range', f'{start}-{end}', '--output', str(output),
                                prefix + f'?part={index}'], check=True)
                        if output.stat().st_size != end - start + 1:
                            raise ValueError('Invalid download byte range')
                        return output

                    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                        chunks = list(pool.map(chunk, range((size + step - 1) // step)))
                    with partial.open('wb') as stream:
                        for part in chunks:
                            with part.open('rb') as source:
                                for block in iter(lambda: source.read(8 * 1024 * 1024), b''):
                                    stream.write(block)
                else:
                    with urllib.request.urlopen(prefix, timeout=90) as response:
                        partial.write_bytes(response.read())
                if partial.stat().st_size != size or (expected and digest(partial) != expected):
                    raise ValueError('Downloaded file length/hash mismatch: ' + name)
                partial.replace(path)
            records.append({'path': name, 'size_bytes': size, 'sha256': digest(path),
                            'publisher_lfs_sha256': expected})
            print(key, name, 'VERIFIED', flush=True)
        record = {**model, 'files': records}
        manifest.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8', newline='\n')
        manifests.append(record)
    report = root / 'artifacts/phase1b/defurnishing-models.json'
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(manifests, indent=2) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, default=SOURCE)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    prepare(args.data_root.resolve(), args.verify_only)
