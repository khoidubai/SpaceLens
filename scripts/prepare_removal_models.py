"""Prepare pinned PowerPaint weights and verify the original author-linked LaMa ZIP."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import zipfile

SOURCE=Path(__file__).resolve().parents[1]


def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def powerpaint(root):
    repo='JunhaoZhuang/PowerPaint-v2-1';revision='5ae2be3ac38b162df209b7ad5de036d339081e33'
    with urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true',timeout=30) as r:metadata=json.load(r)
    target=root/'models/powerpaint-v2-1';target.mkdir(parents=True,exist_ok=True)
    records=[]
    for item in metadata['siblings']:
        name=item['rfilename']
        if name.startswith('.') or name.endswith('.md'):continue
        path=target/name;path.parent.mkdir(parents=True,exist_ok=True)
        expected=item.get('lfs',{}).get('sha256');size=item['size']
        if not path.exists() or (expected and sha(path)!=expected):
            url=f'https://huggingface.co/{repo}/resolve/{revision}/{name}'
            if size>32*1024**2:
                directory=root/'.cache/downloads/powerpaint'/name;directory.mkdir(parents=True,exist_ok=True)
                step=32*1024**2
                def chunk(index):
                    start=index*step;end=min(size,(index+1)*step)-1
                    part=directory/f'{index:05}.part'
                    if not part.exists() or part.stat().st_size!=end-start+1:
                        subprocess.run(['curl.exe' if sys.platform=='win32' else 'curl','--fail','--location','--silent','--show-error','--retry','3','--max-time','600','--range',f'{start}-{end}','--output',str(part),url+f'?chunk={index}'],check=True)
                    if part.stat().st_size!=end-start+1:raise ValueError('Wrong range size')
                    return part
                with ThreadPoolExecutor(max_workers=4) as pool:
                    paths=list(pool.map(chunk,range((size+step-1)//step)))
                partial=path.with_suffix(path.suffix+'.part')
                with partial.open('wb') as output:
                    for part in paths:
                        with part.open('rb') as source:shutil.copyfileobj(source,output,8*1024**2)
                if expected and sha(partial)!=expected:raise ValueError('Published SHA mismatch')
                partial.replace(path)
            else:
                with urllib.request.urlopen(url,timeout=60) as response,path.open('wb') as out:shutil.copyfileobj(response,out)
        actual=sha(path)
        if path.stat().st_size!=size or (expected and actual!=expected):raise ValueError('Artifact verification failed: '+name)
        records.append({'path':name,'bytes':size,'sha256':actual,'publisher_sha256':expected})
        print('VERIFIED',name,size,flush=True)
    (target/'verified-files.json').write_text(json.dumps({'repository':repo,'revision':revision,'files':records},indent=2)+'\n',encoding='utf-8',newline='\n')


def lama(root):
    target=root/'models/lama';path=target/'big-lama.zip.part'
    if not path.exists():path=target/'big-lama.zip'
    if path.stat().st_size!=381428720 or not zipfile.is_zipfile(path):raise ValueError('Original author ZIP missing/incomplete')
    final=target/'big-lama.zip'
    if path!=final:path.replace(final)
    destination=target/'extracted';destination.mkdir(exist_ok=True)
    records=[{'path':final.name,'bytes':final.stat().st_size,'sha256':sha(final)}]
    with zipfile.ZipFile(final) as archive:
        for item in archive.infolist():
            output=(destination/item.filename).resolve()
            if not output.is_relative_to(destination.resolve()):raise ValueError('Unsafe ZIP entry')
            if item.is_dir():output.mkdir(parents=True,exist_ok=True);continue
            output.parent.mkdir(parents=True,exist_ok=True)
            with archive.open(item) as source,output.open('wb') as out:shutil.copyfileobj(source,out)
            records.append({'path':str(output.relative_to(target)).replace('\\','/'),'bytes':output.stat().st_size,'sha256':sha(output)})
        if archive.testzip():raise ValueError('ZIP CRC failure')
    manifest={'author_folder':'1B2x7eQDgecTL0oh3LSIBDGj0fTxs6Ips','author_file':'11RbsVSav3O-fReBsPHBE1nn8kcFIMnKp','publisher_sha256':None,
              'verification':'Author-linked Drive file;size/ZIP CRC and locally computed SHA256,not a publisher checksum','files':records}
    (target/'verified-files.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('VERIFIED original LaMa ZIP',records[0],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,required=True);p.add_argument('--model',choices=['lama','powerpaint'],required=True)
    args=p.parse_args();globals()[args.model](args.data_root.resolve())
