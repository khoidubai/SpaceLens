"""Freeze existing real1C image/mask bytes for matched20px comparisons."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil


def prepare(root):
    import cv2
    import numpy as np
    from PIL import Image
    target=root/'artifacts/phase1c-removal-pilots/cases';target.mkdir(parents=True,exist_ok=True)
    entries=[('owner-current20','aedbd004d51649c9844c1f442ad3206f',None),
             ('desk-tv20','5546ee60814b4a829b8aad107b6ac960',[1])]
    for name,identity,selection in entries:
        folder=target/name
        if folder.exists():raise FileExistsError('Keep frozen case immutable')
        folder.mkdir();source=root/'artifacts/phase1c'/identity
        shutil.copyfile(source/'input.png',folder/'input.png')
        if selection is None:
            job=json.loads((source/'job.json').read_text(encoding='utf-8'))
            if job['request']['grow']!=20:raise ValueError('Owner case must have actual20px mask')
            selection=job['request']['selected_ids']
            shutil.copyfile(source/'removal-mask.png',folder/'mask20.png')
        else:
            objects=json.loads((source/'objects.json').read_text(encoding='utf-8'))
            image=Image.open(source/'input.png');mask=np.zeros((image.height,image.width),dtype=bool)
            for obj in objects:
                if obj['id'] in selection:mask|=np.array(Image.open(source/obj['mask_file']))>0
            mask=cv2.dilate(mask.astype(np.uint8),np.ones((41,41),np.uint8))*255
            Image.fromarray(mask).save(folder/'mask20.png')
        records=[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [folder/'input.png',folder/'mask20.png']]
        record={'id':name,'source_job':identity,'selected_ids':selection,'mask_expansion_pixels':20,
                'privacy':'Owner case retained locally;no capture included in shared memory' if name.startswith('owner') else 'Official Desk sample', 'files':records}
        (folder/'case.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
        print(name,'FROZEN',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,required=True)
    prepare(p.parse_args().data_root.resolve())
