"""Audit the actual public-scene browser integration jobs;never generate results."""
import argparse
import hashlib
import json
from pathlib import Path

RUNS=['e9c29b1344184c089d1dadd3652c16ab','cc1f62ddbda84b5587caa5796625a813',
      '3e7af998278c40bcbf863ad8250c4d73','8b80794168cb4fd4bdc864d24eedfc76',
      '82834d3a20294f97843037133d54fd5b']

def validate(root,extra):
    import cv2
    import numpy as np
    from PIL import Image
    records=[]
    for identity in RUNS+extra:
        folder=root/'artifacts/phase1c'/identity
        job=json.loads((folder/'job.json').read_text(encoding='utf-8'))
        metrics=json.loads((folder/'metrics.json').read_text(encoding='utf-8'))
        assert job['status']=='completed'
        assert metrics['working_input_sha256']=='e383b9b2a3607e631be7e0655252218fc4751960dba52472d1a6d9708f0bfcf0'
        if job['operation']=='remove':
            request=job['request'];parent=root/'artifacts/phase1c'/request['segmentation_id']
            image=np.array(Image.open(folder/'input.png').convert('RGB'))
            mask=np.zeros(image.shape[:2],dtype=np.uint8)
            for obj in json.loads((parent/'objects.json').read_text(encoding='utf-8')):
                if obj['id'] in request['selected_ids']:
                    mask|=(np.array(Image.open(parent/obj['mask_file']))>0).astype(np.uint8)
            grow=request['grow']
            if grow:mask=cv2.dilate(mask,np.ones((grow*2+1,grow*2+1),np.uint8))
            assert np.array_equal(mask>0,np.array(Image.open(folder/'removal-mask.png'))>0)
            result=np.array(Image.open(folder/'result.png').convert('RGB'))
            assert np.array_equal(image[mask==0],result[mask==0])
            assert list(Image.open(folder/'raw-model.png').size)==metrics['diffusion_size']
            if request['model']=='sdxl':assert metrics['prompt']==request['background_prompt']
        if job['operation']=='suggest':
            assert metrics['raw_suggestion'] and len(metrics['background_suggestion'])<=400
            if job['request']['model']=='qwen4b':
                assert metrics['peak_gpu_allocated_bytes'] is None
                assert metrics['native_gpu_offload_layers'][0]>0
        files=[]
        for path in sorted(folder.glob('*')):
            if path.suffix not in {'.png','.json','.txt'}:continue
            with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
            files.append(dict(path=path.name,bytes=path.stat().st_size,sha256=digest))
        records.append(dict(id=identity,created_utc=job['created_utc'],operation=job['operation'],request=job['request'],metrics=metrics,files=files,validation='PASS'))
    destination=Path(__file__).resolve().parents[1]/'research/experiments/phase1c-008/validation.json'
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(dict(task='PHASE1C-008',ground_truth_accuracy=None,runs=records),indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'PASS:{len(records)}actual browser jobs;matched inputs,masks,real outputs and outside-mask pixels')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--data-root',type=Path,required=True)
    parser.add_argument('--extra-job',action='append',default=[])
    args=parser.parse_args();validate(args.data_root,args.extra_job)
