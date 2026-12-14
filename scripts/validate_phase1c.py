"""Verify actual1C mask exports,selection unions and unchanged outside pixels."""
import argparse
import hashlib
import json
from pathlib import Path


def validate(root, identities, report_path, task='PHASE1C-001'):
    import cv2
    import numpy as np
    from PIL import Image
    rows=[]
    for identity in identities:
        if len(identity)!=32 or any(c not in '0123456789abcdef' for c in identity):raise ValueError('Invalid identity')
        folder=root/'artifacts/phase1c'/identity
        job=json.loads((folder/'job.json').read_text(encoding='utf-8'))
        metrics=json.loads((folder/'metrics.json').read_text(encoding='utf-8'))
        assert job['status']=='completed' and metrics['stages']
        image=np.array(Image.open(folder/'input.png').convert('RGB'))
        if job['operation']=='segment':
            objects=json.loads((folder/'objects.json').read_text(encoding='utf-8'))
            assert len({o['id'] for o in objects})==len(objects)==metrics['accepted']
            for obj in objects:
                mask=np.array(Image.open(folder/obj['mask_file']))
                assert mask.shape==image.shape[:2] and set(np.unique(mask))<={0,255}
                assert int((mask>0).sum())==obj['mask_pixels']
        else:
            parent=root/'artifacts/phase1c'/job['request']['segmentation_id']
            objects=json.loads((parent/'objects.json').read_text(encoding='utf-8'))
            mask=np.zeros(image.shape[:2],dtype=bool)
            for obj in objects:
                if obj['id'] in job['request']['selected_ids']:
                    mask |= np.array(Image.open(parent/obj['mask_file']))>0
            radius=job['request']['grow']
            if radius:mask=cv2.dilate(mask.astype(np.uint8),np.ones((2*radius+1,2*radius+1),np.uint8)).astype(bool)
            assert np.array_equal(mask,np.array(Image.open(folder/'removal-mask.png'))>0)
            result=np.array(Image.open(folder/'result.png').convert('RGB'))
            assert result.shape==image.shape and np.array_equal(result[~mask],image[~mask])
            metrics['verified_changed_pixels']=int(np.any(result!=image,axis=-1).sum())
        files=[]
        for path in sorted(folder.iterdir()):
            if path.suffix not in {'.png','.json'}:continue
            files.append({'path':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
        rows.append({'id':identity,'status':'PASS','job':job,'metrics':metrics,'files':files})
    report={'task':task,'status':'PASS','scope':'Actual official Desk pilots;no ground-truth accuracy','runs':rows}
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS:',len(rows),'real jobs;individual masks,selected union and outside-mask preservation verified')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',required=True,type=Path)
    p.add_argument('--jobs',nargs='+',required=True);p.add_argument('--report',required=True,type=Path)
    p.add_argument('--task',default='PHASE1C-001')
    a=p.parse_args();validate(a.data_root,a.jobs,a.report,a.task)
