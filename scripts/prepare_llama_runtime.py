"""Prepare official SHA-verified portable Windows GPU llama.cpp runtime."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import zipfile
import urllib.request
import shutil

def prepare(root,backend="cuda124"):
    record=json.loads((root/('.cache/llama-selected.json' if backend=='cuda124' else '.cache/llama-selected-vulkan.json')).read_text(encoding='utf-8'))
    folder=root/'.cache/tools'/('llama-'+record['tag']+'-'+backend);folder.mkdir(parents=True,exist_ok=True)
    def fetch(item):
        archive=root/'.cache/downloads'/item['name'];archive.parent.mkdir(parents=True,exist_ok=True)
        expected=item['digest'].removeprefix('sha256:')
        def digest():
            with archive.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
        if not archive.is_file() or digest()!=expected:
            prefix=archive.stat().st_size if archive.exists() and archive.stat().st_size<item['size'] else 0
            parts=root/'.cache/downloads/llama-parts'/expected;parts.mkdir(parents=True,exist_ok=True)
            step=16*1024**2
            ranges=[(start,min(item['size'],start+step)-1) for start in range(prefix,item['size'],step)]
            def chunk(bounds):
                start,end=bounds;part=parts/f'{start}-{end}.part'
                if not part.exists() or part.stat().st_size!=end-start+1:
                    req=urllib.request.Request(item['browser_download_url']+f'?part={start}&nonce={time.time_ns()}',headers={'Range':f'bytes={start}-{end}'})
                    with urllib.request.urlopen(req,timeout=120) as response,part.open('wb') as out:
                        if response.status!=206:raise ValueError('Release server did not honor range')
                        shutil.copyfileobj(response,out,1024**2)
                if part.stat().st_size!=end-start+1:raise ValueError('Release range incomplete')
                return part
            with ThreadPoolExecutor(max_workers=4) as pool:paths=list(pool.map(chunk,ranges))
            temporary=archive.with_suffix('.assembled')
            with temporary.open('wb') as out:
                if prefix:
                    with archive.open('rb') as inp:shutil.copyfileobj(inp,out,8*1024**2)
                for part in paths:
                    with part.open('rb') as inp:shutil.copyfileobj(inp,out,8*1024**2)
            with temporary.open('rb') as inp:actual=hashlib.file_digest(inp,'sha256').hexdigest()
            if actual!=expected:raise ValueError('Assembled release SHA mismatch')
            temporary.replace(archive)
        if digest()!=expected:raise ValueError('Official release SHA mismatch')
        return archive,dict(name=item['name'],url=item['browser_download_url'],bytes=archive.stat().st_size,sha256=expected)
    with ThreadPoolExecutor(max_workers=2) as pool:downloads=list(pool.map(fetch,record['assets']))
    for archive,item in downloads:
        with zipfile.ZipFile(archive) as zipped:
            if zipped.testzip():raise ValueError('ZIP CRC mismatch')
            for entry in zipped.infolist():
                if not (folder/entry.filename).resolve().is_relative_to(folder.resolve()):raise ValueError('Unsafe ZIP path')
            zipped.extractall(folder)
        print('VERIFIED',item['name'],flush=True)
    (folder/'verified-runtime.json').write_text(json.dumps(dict(tag=record['tag'],files=[x[1] for x in downloads],extracted_files=[dict(path=str(p.relative_to(folder)).replace(chr(92),'/'),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(folder.rglob('*')) if p.suffix.lower() in {'.exe','.dll'}]),indent=2)+'\n',encoding='utf-8')
    print(folder,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,required=True);p.add_argument('--backend',choices=['cuda124','vulkan'],default='cuda124')
    a=p.parse_args();prepare(a.data_root,a.backend)
