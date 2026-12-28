"""Audit real pilot payloads and write a local side-by-side result page."""
import argparse
import hashlib
import html
import json
from pathlib import Path

SOURCE=Path(__file__).resolve().parents[1]

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def report(root):
    from PIL import Image
    import numpy as np
    folder=root/'artifacts/phase1c007';folder.mkdir(parents=True,exist_ok=True)
    rows=[];cards=[]
    for path in sorted(folder.glob('*/metrics.json')):
        metrics=json.loads(path.read_text(encoding='utf-8'));directory=path.parent
        row=dict(run=directory.name,metrics=metrics,validation='failure retained')
        files=[]
        for file in sorted(directory.iterdir()):
            if file.suffix not in {'.json','.png','.txt','.py'}:continue
            files.append(dict(path=file.name,bytes=file.stat().st_size,sha256=sha(file)))
        row['files']=files
        if metrics['status']=='completed':
            assert metrics['input_sha256']=='e383b9b2a3607e631be7e0655252218fc4751960dba52472d1a6d9708f0bfcf0'
            assert sha(directory/'input.png')==metrics['input_sha256']
            assert sha(directory/'mask20.png')==metrics['mask_sha256']
            if (directory/'result.png').exists():
                source=np.array(Image.open(directory/'input.png').convert('RGB'))
                result=np.array(Image.open(directory/'result.png').convert('RGB'))
                mask=np.array(Image.open(directory/'mask20.png').convert('L'))>0
                assert result.shape==source.shape and np.array_equal(result[~mask],source[~mask])
                raw=Image.open(directory/'raw-model.png')
                assert list(raw.size)==metrics['inference_size']
                row['validation']='PASS:real dimensions,matched image/mask,exact outside-mask preservation'
                cards.append(f'<article><h2>{html.escape(directory.name)}</h2><p>{html.escape(row["validation"])}</p>'+
                    ''.join(f'<figure><img src="{directory.name}/{name}"><figcaption>{name}</figcaption></figure>' for name in ['input.png','mask20.png','raw-model.png','result.png'])+'</article>')
            else:
                text=(directory/'response.txt').read_text(encoding='utf-8').strip()
                assert text==metrics['response'].strip() and text
                row['validation']='PASS:actual model response and input hashes'
                cards.append(f'<article><h2>{html.escape(directory.name)}</h2><pre>{html.escape(text)}</pre></article>')
        else:
            cards.append(f'<article><h2>{html.escape(directory.name)}</h2><pre>{html.escape(str(metrics.get("error")))}</pre></article>')
        rows.append(row)
    access=json.loads((SOURCE/'research/experiments/phase1c-007/access.json').read_text(encoding='utf-8'))
    output=SOURCE/'research/experiments/phase1c-007/validation.json'
    output.write_text(json.dumps(dict(task='PHASE1C-007',ground_truth_accuracy=None,runs=rows,flux=access),indent=2)+'\n',encoding='utf-8',newline='\n')
    page='<meta charset="utf-8"><title>SpaceLens actual five-model pilot</title><style>body{font:16px system-ui;margin:2rem;background:#f4f5f9}article{background:white;padding:1rem;margin:1rem 0}figure{display:inline-block;width:23%;vertical-align:top;margin:.5%}img{width:100%}pre{white-space:pre-wrap}</style><h1>SpaceLens actual pilot results</h1><p>Official public Desk. No ground-truth accuracy. Native output and strict composition are separate. Failures retained.</p><article><h2>FLUX.1 Fill dev: blocked, not run</h2><p>Official gated repository returned HTTP401. No weights downloaded; no GPU time or memory measurement available.</p></article>'+''.join(cards)
    (folder/'report.html').write_text(page,encoding='utf-8')
    print('Validated',len(rows),'actual attempts;report',folder/'report.html')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,required=True)
    report(p.parse_args().data_root)
