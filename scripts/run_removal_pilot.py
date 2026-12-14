"""Measure real matched removal models in isolated interpreters;never fallback."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import traceback

SOURCE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SOURCE))
os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'


def run(args):
    start=time.perf_counter()
    import cv2
    import numpy as np
    from PIL import Image
    import psutil
    import torch
    from services.api.lab.common import gpu_lease,write,digest,read
    from ml.defurnishing.removal_adapters import infer
    folder=args.output.resolve()
    if folder.exists() and any(folder.iterdir()):raise FileExistsError('Fresh output ID required')
    folder.mkdir(parents=True,exist_ok=True)
    case=args.data_root/'artifacts/phase1c-removal-pilots/cases'/args.case
    image=Image.open(case/'input.png').convert('RGB');mask=Image.open(case/'mask20.png').convert('L')
    image.save(folder/'input.png');mask.save(folder/'mask20.png')
    w,h=image.size;scale=512/max(w,h);size=(max(64,round(w*scale/8)*8),max(64,round(h*scale/8)*8))
    small=image.resize(size,Image.Resampling.LANCZOS);smallmask=mask.resize(size,Image.Resampling.NEAREST)
    report={'case':args.case,'model':args.model,'status':'running','stages':[],
            'input_sha256':digest(case/'input.png'),'mask_sha256':digest(case/'mask20.png'),
            'mask_expansion_pixels':20,'working_size':list(image.size),'inference_size':list(size),
            'precision':'float32' if args.model=='lama' else 'float16','accuracy':None}
    stop=threading.Event();sample={'sampled_board_peak_bytes':0,'peak_worker_rss_bytes':0}
    def monitor():
        process=psutil.Process()
        while not stop.is_set():
            sample['peak_worker_rss_bytes']=max(sample['peak_worker_rss_bytes'],process.memory_info().rss)
            try:
                raw=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True,timeout=5,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                sample['sampled_board_peak_bytes']=max(sample['sampled_board_peak_bytes'],int(raw.strip().splitlines()[0])*1024**2)
            except (OSError,ValueError,subprocess.SubprocessError):pass
            stop.wait(.5)
    def update(stage):
        print(stage,flush=True);write(folder/'progress.json',{'stage':stage,'elapsed_seconds':time.perf_counter()-start})
    thread=threading.Thread(target=monitor,daemon=True);thread.start()
    try:
        with gpu_lease(args.data_root):
            report['gpu']=torch.cuda.get_device_name()
            if args.model=='reference':
                from ml.defurnishing.models import inpaint
                config=read(SOURCE/'configs/defurnishing.json')
                config['profile'].update(steps=35,seed=73,guidance_scale=9.,controlnet_conditioning_scale=.6)
                edges=cv2.Canny(cv2.cvtColor(np.array(image),cv2.COLOR_RGB2GRAY),100,200);edges[np.array(mask)>0]=0
                view={'image':image,'mask':np.array(mask)>0,'edges':edges,
                    'inpaint_prompt':'a photograph of the same indoor room, clean bare architectural surfaces, continuous surrounding wall and floor texture, empty space, no objects',
                    'negative_prompt':'furniture, objects, people, television, screen, warped walls, extra windows'}
                inpaint(args.data_root,config,[view],report['stages'],update)
                prediction=Image.fromarray(view['clean_rgb']);report['profile']='phase1c-reference35-seed73-control0.6-matched20'
            else:
                raw=infer(args.data_root,args.model,small,smallmask,report,update)
                raw.save(folder/'raw-model.png')
                prediction=raw.resize(image.size,Image.Resampling.LANCZOS)
                report['profile']=args.model+'-512-matched20-v1'
            original=np.array(image);maskarray=np.array(mask)>0
            result=np.where(maskarray[...,None],np.array(prediction),original)
            assert np.array_equal(result[~maskarray],original[~maskarray])
            Image.fromarray(result).save(folder/'result.png')
            report.update(status='completed',outside_mask_preserved=True,output_bytes=(folder/'result.png').stat().st_size)
    except Exception as error:
        report.update(status='failed',error=type(error).__name__+': '+str(error));traceback.print_exc();raise
    finally:
        stop.set();thread.join(timeout=6);report.update(sample,total_worker_seconds=time.perf_counter()-start,
            timing_scope='Imports,checkpoint/hash/model loading,queue,inference,composition and PNG writes;excludes frozen-case preparation',
            board_scope='Whole GPU including desktop/background,sampled0.5s plus query overhead')
        write(folder/'metrics.json',report)
    print(json.dumps({'status':report['status'],'total_worker_seconds':report['total_worker_seconds']}),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,required=True)
    p.add_argument('--case',choices=['owner-current20','desk-tv20'],required=True);p.add_argument('--model',choices=['reference','lama','powerpaint'],required=True)
    p.add_argument('--output',type=Path,required=True);run(p.parse_args())
