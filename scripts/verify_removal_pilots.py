"""Verify matched real20px pilots and prepare local-only comparison sheets."""
import argparse
import hashlib
import json
from pathlib import Path


def verify(root,report_path):
    import numpy as np
    from PIL import Image,ImageDraw
    prefix=root/'artifacts/phase1c-removal-pilots';rows=[]
    mapping={'desk-tv20':{'reference':'desk-tv20-reference-001','lama':'desk-tv20-lama-002','powerpaint':'desk-tv20-powerpaint-001'},
             'owner-current20':{kind:f'owner-current20-{kind}-001' for kind in ['reference','lama','powerpaint']}}
    for case,models in mapping.items():
        source=prefix/'cases'/case
        original=Image.open(source/'input.png').convert('RGB');mask=np.array(Image.open(source/'mask20.png'))>0
        hashes=[hashlib.sha256((source/name).read_bytes()).hexdigest() for name in ['input.png','mask20.png']]
        width=384;height=round(original.height/original.width*width)
        sheet=Image.new('RGB',(width*4,height+64),'#182332');draw=ImageDraw.Draw(sheet)
        draw.text((8,8),'Matched20px mask;'+('owner image:local only' if case.startswith('owner') else 'official Desk sample'),fill='white')
        sheet.paste(original.resize((width,height)),(0,64));draw.text((8,40),'Input',fill='white')
        for column,(kind,identity) in enumerate(models.items(),1):
            folder=prefix/identity;m=json.loads((folder/'metrics.json').read_text(encoding='utf-8'))
            assert m['status']=='completed' and m['input_sha256']==hashes[0] and m['mask_sha256']==hashes[1]
            assert m['mask_expansion_pixels']==20
            result=Image.open(folder/'result.png').convert('RGB')
            assert result.size==original.size
            assert np.array_equal(np.array(result)[~mask],np.array(original)[~mask])
            if kind=='lama':assert m['strict_loading']=='<All keys matched successfully>'
            if kind=='powerpaint':
                assert m['strict_loading']['brushnet']=='All keys matched'
                assert m['strict_loading']['learned_text']=='<All keys matched successfully>'
                assert not any(m['safety_flags'])
            sheet.paste(result.resize((width,height)),(column*width,64));draw.text((column*width+8,40),kind,fill='white')
            files=[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(folder.iterdir()) if p.suffix in {'.png','.json'}]
            rows.append({'run':identity,'validation':'PASS:matched image/mask,pixel preservation,restored weights','metrics':m,'files':files})
        sheet.save(prefix/(case+'-comparison.png'))
    failed=json.loads((prefix/'desk-tv20-lama-001/metrics.json').read_text(encoding='utf-8'))
    assert failed['status']=='failed'
    report={'task':'PHASE1C-003','ground_truth_accuracy':None,'runs':rows,'preserved_failed_attempt':failed,
            'weights':{kind:json.loads((root/path/'verified-files.json').read_text(encoding='utf-8')) for kind,path in [('lama','models/lama'),('powerpaint','models/powerpaint-v2-1')]},
            'privacy':'Owner image/mask/results remain local;only hashes and compute metrics committed'}
    report_path.parent.mkdir(parents=True,exist_ok=True);report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    for row in rows:
        m=row['metrics'];stage=m['stages'][-1]
        print(row['run'],'inference_s=',round(stage['inference_seconds'],4),'worker_s=',round(m['total_worker_seconds'],4),
              'allocated_GiB=',round(stage['gpu_peak_allocated_bytes']/1024**3,4),'reserved_GiB=',round(stage['gpu_peak_reserved_bytes']/1024**3,4))
    print('PASS6actual matched runs;1failed attempt preserved;no GT accuracy')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();verify(a.data_root,a.report)
