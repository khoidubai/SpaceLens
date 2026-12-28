"""Fetch pinned official SmolVLM files and verify publisher LFS hashes."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

REPO='HuggingFaceTB/SmolVLM-256M-Instruct'
REVISION='d039ab0d4b9311b617e8ffec1d06c8464364aeb3'

def prepare(root):
    from huggingface_hub import snapshot_download
    folder=root/'models/smolvlm-256m'
    snapshot_download(REPO,revision=REVISION,local_dir=folder,
        allow_patterns=['*.json','*.txt','README.md'])
    with urllib.request.urlopen(f'https://huggingface.co/api/models/{REPO}/revision/{REVISION}?blobs=true') as r:metadata=json.load(r)
    item=next(x for x in metadata['siblings'] if x['rfilename']=='model.safetensors')
    target=folder/'model.safetensors'
    if not target.is_file():
        parts=root/'.cache/downloads/smolvlm';parts.mkdir(parents=True,exist_ok=True)
        size=item['size'];step=32*1024**2
        def chunk(i):
            start=i*step;end=min(size,(i+1)*step)-1;part=parts/f'{i:03}.part'
            if not part.exists() or part.stat().st_size!=end-start+1:
                subprocess.run(['curl.exe','--ipv4','--connect-timeout','10','--fail','--location','--silent','--show-error','--retry','3','--max-time','300','--range',f'{start}-{end}','--output',str(part),f'https://huggingface.co/{REPO}/resolve/{REVISION}/model.safetensors?chunk={i}&nonce={time.time_ns()}'],check=True)
            if part.stat().st_size!=end-start+1:raise ValueError('Incorrect chunk size')
            print('Downloaded chunk',i,flush=True)
            return part
        with ThreadPoolExecutor(max_workers=2) as pool:chunks=list(pool.map(chunk,range((size+step-1)//step)))
        temporary=target.with_suffix('.part')
        with temporary.open('wb') as out:
            for part in chunks:
                with part.open('rb') as source:
                    import shutil
                    shutil.copyfileobj(source,out)
        with temporary.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=item['lfs']['sha256']:raise ValueError('Model publisher checksum mismatch')
        temporary.replace(target)
    files=[]
    for item in metadata['siblings']:
        path=folder/item['rfilename']
        if not path.is_file() or item['rfilename'].startswith('.'):continue
        with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        expected=item.get('lfs',{}).get('sha256')
        if expected and sha!=expected:raise ValueError('Publisher checksum mismatch')
        files.append(dict(path=item['rfilename'],bytes=path.stat().st_size,sha256=sha,publisher_sha256=expected))
    (folder/'verified-files.json').write_text(json.dumps(dict(repository=REPO,revision=REVISION,license='Apache-2.0',files=files),indent=2)+'\n',encoding='utf-8')
    print('Verified',len(files),'files',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,required=True)
    prepare(p.parse_args().data_root)
