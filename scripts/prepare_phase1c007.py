"""Verified pinned public checkpoint preparation for the authorized five-model pilot."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import urllib.request

SOURCE=Path(__file__).resolve().parents[1]
MODELS={
    'objectclear':'jixin0101/ObjectClear',
    'sdxl':'diffusers/stable-diffusion-xl-1.0-inpainting-0.1',
    'qwen2b':'Qwen/Qwen3-VL-2B-Instruct',
    'qwen4b':'Qwen/Qwen3-VL-4B-Instruct-GGUF',
}

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def selected(kind,name):
    if name.startswith('.') or name.endswith('.md'):return False
    if kind=='qwen4b':return name in {'Qwen3VL-4B-Instruct-Q4_K_M.gguf','mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf'}
    if kind in {'sdxl','objectclear'}:
        return (name.endswith(('.json','.txt')) and not any(x in name for x in ['onnx/','openvino/'])) or name.endswith('.fp16.safetensors')
    return name.endswith(('.json','.txt','.safetensors')) and '/' not in name

def prepare(root,kinds):
    audit=json.loads((SOURCE/'research/experiments/phase1c-007/source-audit.json').read_text(encoding='utf-8'))
    cache=root/'.cache/phase1c007-downloads';cache.mkdir(parents=True,exist_ok=True)
    known={}
    for kind in kinds:
        repo=MODELS[kind];record=audit[repo];folder=root/'models'/('phase1c007-'+kind);folder.mkdir(parents=True,exist_ok=True)
        files=[x for x in record['files'] if selected(kind,x['rfilename'])]
        print('PREPARING',kind,len(files),sum(x.get('size',0) for x in files),flush=True)
        manifest=[]
        for item in files:
            name=item['rfilename'];size=item['size'];expected=item.get('lfs',{}).get('sha256')
            target=folder/name;target.parent.mkdir(parents=True,exist_ok=True)
            url=f'https://huggingface.co/{repo}/resolve/{record["revision"]}/{name}'
            valid=target.is_file() and target.stat().st_size==size and (not expected or sha(target)==expected)
            if not valid and expected and expected in known:
                shutil.copyfile(known[expected],target);valid=True
            if not valid:
                if size>8*1024**2:
                    parts=cache/(expected or kind+'-'+name.replace('/','_'));parts.mkdir(parents=True,exist_ok=True)
                    step=16*1024**2
                    def chunk(i):
                        start=i*step;end=min(size,(i+1)*step)-1;part=parts/f'{i:05}.part'
                        if not part.exists() or part.stat().st_size!=end-start+1:
                            error=None
                            for attempt in range(3):
                                try:
                                    req=urllib.request.Request(url+f'?download=true&chunk={i}&nonce={time.time_ns()}',headers={'Range':f'bytes={start}-{end}'})
                                    with urllib.request.urlopen(req,timeout=120) as response,part.open('wb') as out:
                                        if response.status!=206:raise ValueError('Server did not honor byte range')
                                        shutil.copyfileobj(response,out,1024**2)
                                    if part.stat().st_size!=end-start+1:raise OSError('Short ranged response')
                                    error=None;break
                                except (OSError,TimeoutError) as exc:
                                    error=exc;time.sleep(1)
                            if error:raise error
                        if part.stat().st_size!=end-start+1:raise ValueError('Wrong range size')
                        return part
                    with ThreadPoolExecutor(max_workers=8) as pool:
                        paths=list(pool.map(chunk,range((size+step-1)//step)))
                    temporary=target.with_suffix(target.suffix+'.part')
                    with temporary.open('wb') as out:
                        for path in paths:
                            with path.open('rb') as inp:shutil.copyfileobj(inp,out,8*1024**2)
                    if expected and sha(temporary)!=expected:raise ValueError('Publisher SHA mismatch: '+name)
                    temporary.replace(target)
                else:
                    with urllib.request.urlopen(url,timeout=60) as response,target.open('wb') as out:shutil.copyfileobj(response,out)
            actual=sha(target)
            if target.stat().st_size!=size or (expected and actual!=expected):raise ValueError('Verification failed: '+name)
            if expected:known[expected]=target
            manifest.append(dict(path=name,bytes=size,sha256=actual,publisher_sha256=expected))
            print('VERIFIED',kind,name,size,flush=True)
        (folder/'verified-files.json').write_text(json.dumps(dict(repository=repo,revision=record['revision'],files=manifest),indent=2)+'\n',encoding='utf-8',newline='\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,required=True)
    p.add_argument('--models',nargs='+',choices=list(MODELS),default=list(MODELS))
    a=p.parse_args();prepare(a.data_root,a.models)
