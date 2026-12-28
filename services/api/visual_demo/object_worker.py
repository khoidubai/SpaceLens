"""Real DINO/SAM2 instance selection and SD-ControlNet removal, without3D."""
import argparse
import json
from pathlib import Path
import time
import traceback

from services.api.lab.common import gpu_lease, write, read, digest
from services.api.visual_demo.storage import Store


def detect(root, config, image, folder, request, metrics, update):
    import numpy as np
    from PIL import Image
    import torch
    from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection, Sam2Model, Sam2Processor
    from ml.defurnishing.models import Stage, release, verified_path, load_checked, PROMPT
    objects = []
    prompt = request['categories'].strip() or (PROMPT+' air conditioner . wardrobe . bookshelf . shoe .')
    if not prompt.endswith('.'):
        prompt += ' .'
    metrics['prompt'] = prompt
    with Stage('GroundingDINO instance detection', metrics['stages'], update) as stage:
        path = verified_path(root, config['models']['dino'])
        processor = AutoProcessor.from_pretrained(path, local_files_only=True)
        model = load_checked(AutoModelForZeroShotObjectDetection, path)
        stage.inference_start()
        inputs = processor(images=image, text=prompt, return_tensors='pt', size={'shortest_edge':640,'longest_edge':1024}).to('cuda')
        with torch.inference_mode():
            prediction = model(**inputs)
        found = processor.post_process_grounded_object_detection(prediction, inputs.input_ids,
            threshold=request['threshold'], text_threshold=.25, target_sizes=[(image.height,image.width)])[0]
        names = found.get('text_labels', found.get('labels'))
        # Class-agnostic NMS avoids duplicate proposals under synonym labels.
        for i in found['scores'].argsort(descending=True).cpu().tolist():
            box = found['boxes'][i].cpu().numpy()
            duplicate = False
            for previous in objects:
                other = np.array(previous['box'])
                intersection = np.maximum(0,np.minimum(box[2:],other[2:])-np.maximum(box[:2],other[:2])).prod()
                union = np.maximum(0,box[2:]-box[:2]).prod()+np.maximum(0,other[2:]-other[:2]).prod()-intersection
                if intersection/max(float(union),1e-6)>.65:
                    duplicate = True;break
            if not duplicate:
                objects.append({'id':len(objects)+1,'label':str(names[i]),'score':float(found['scores'][i]),'box':box.tolist()})
            if len(objects)>=64:break
        stage.inference_end()
        del model, processor, inputs, prediction, found
    release()
    accepted=[]
    with Stage('SAM2.1 instance masks', metrics['stages'], update) as stage:
        if objects:
            path = verified_path(root, config['models']['sam'])
            processor = Sam2Processor.from_pretrained(path, local_files_only=True)
            model = load_checked(Sam2Model,path)
            for index, obj in enumerate(objects):
                update(f'SAM2.1 mask {index+1}/{len(objects)}')
                stage.inference_start()
                inputs = processor(images=image,input_boxes=[[obj['box']]],return_tensors='pt').to('cuda')
                with torch.inference_mode(),torch.autocast('cuda',dtype=torch.bfloat16):
                    output = model(**inputs,multimask_output=False)
                mask = processor.post_process_masks(output.pred_masks.float().cpu(),inputs['original_sizes'])[0]
                mask = mask.numpy().reshape((-1,image.height,image.width))[0].astype(bool)
                obj['mask_pixels']=int(mask.sum())
                if 0 < mask.mean() < .75:
                    obj['mask_file']=f'mask-{obj["id"]:03d}.png'
                    Image.fromarray(mask.astype(np.uint8)*255).save(folder/obj['mask_file'])
                    accepted.append(obj)
                stage.inference_end()
                del inputs,output,mask
            del model,processor
    release()
    metrics.update(proposals=len(objects),accepted=len(accepted),rejected_masks=len(objects)-len(accepted))
    write(folder/'objects.json',accepted)


def remove(root, config, image, folder, request, metrics, update):
    import cv2
    import numpy as np
    from PIL import Image
    from ml.defurnishing.models import inpaint
    parent = root/'artifacts/phase1c'/request['segmentation_id']
    objects = read(parent/'objects.json')
    selected = [o for o in objects if o['id'] in request['selected_ids']]
    if len(selected)!=len(set(request['selected_ids'])):
        raise ValueError('Selection does not match available masks')
    mask = np.zeros((image.height,image.width),dtype=bool)
    for obj in selected:
        mask |= np.array(Image.open(parent/obj['mask_file']).convert('L'))>0
    grow=request['grow']
    if grow:
        mask=cv2.dilate(mask.astype(np.uint8),np.ones((2*grow+1,2*grow+1),np.uint8)).astype(bool)
    if not mask.any():raise ValueError('Empty removal mask')
    Image.fromarray(mask.astype(np.uint8)*255).save(folder/'removal-mask.png')
    model=request.get('model','sd-controlnet')
    metrics['removal_model']=model
    if model in {'sdxl','objectclear'}:
        from ml.defurnishing.advanced_models import infer
        prediction=infer(root,model,image,Image.fromarray(mask.astype(np.uint8)*255),folder,
            request.get('background_prompt','').strip(),metrics,update)
        original=np.array(image)
        result=np.where(mask[...,None],np.array(prediction.resize(image.size,Image.Resampling.LANCZOS)),original)
        assert np.array_equal(result[~mask],original[~mask])
        Image.fromarray(result).save(folder/'result.png')
        metrics.update(selected_ids=request['selected_ids'],mask_pixels=int(mask.sum()),outside_mask_pixels_preserved=True)
        return
    if model!='sd-controlnet':
        from ml.defurnishing.removal_adapters import infer
        w,h=image.size;scale=512/max(w,h)
        size=(max(64,round(w*scale/8)*8),max(64,round(h*scale/8)*8))
        small=image.resize(size,Image.Resampling.LANCZOS)
        small_mask=Image.fromarray(mask.astype(np.uint8)*255).resize(size,Image.Resampling.NEAREST)
        prediction=infer(root,model,small,small_mask,metrics,update)
        prediction.save(folder/'raw-model.png')
        original=np.array(image)
        result=np.where(mask[...,None],np.array(prediction.resize(image.size,Image.Resampling.LANCZOS)),original)
        assert np.array_equal(result[~mask],original[~mask])
        Image.fromarray(result).save(folder/'result.png')
        metrics.update(profile=model+'-512-v1',selected_ids=request['selected_ids'],mask_pixels=int(mask.sum()),
            outside_mask_pixels_preserved=True,diffusion_size=list(size))
        return
    rgb=np.array(image)
    edges=cv2.Canny(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),100,200)
    edges[mask]=0  # Never guide the inpaint model to redraw selected object edges.
    view={'image':image,'mask':mask,'edges':edges}
    # A separately named1C configuration; historical pilot defaults are unchanged.
    config['profile'].update(steps=35,seed=73,guidance_scale=9.0,controlnet_conditioning_scale=.6)
    view['inpaint_prompt']='a photograph of the same indoor room, clean bare architectural surfaces, continuous surrounding wall and floor texture, empty space, no objects'
    context=request.get('background_prompt','').strip()
    if context:
        view['inpaint_prompt'] = context+', photograph of the same room, matching architectural perspective'
    metrics['background_prompt']=context
    view['negative_prompt']='furniture, objects, people, '+', '.join(o['label'] for o in selected)+', television, screen, warped walls, extra windows'
    metrics['profile']='phase1c-selected-objects-sd512-35steps-seed73-control0.6-v2'
    metrics['inpaint_settings']={k:config['profile'][k] for k in ['steps','seed','guidance_scale','controlnet_conditioning_scale']}
    metrics['inpaint_prompt']=view['inpaint_prompt'];metrics['negative_prompt']=view['negative_prompt']
    inpaint(root,config,[view],metrics['stages'],update)
    assert np.array_equal(view['clean_rgb'][~mask],rgb[~mask])
    Image.fromarray(view['clean_rgb']).save(folder/'result.png')
    metrics.update(selected_ids=request['selected_ids'],mask_pixels=int(mask.sum()),
        outside_mask_pixels_preserved=True,diffusion_size=view['diffusion_size'])


def run(root, identity):
    start=time.perf_counter()
    import torch
    from PIL import Image,ImageOps
    store=Store(root)
    from services.api.visual_demo.storage import ID
    if not ID.fullmatch(identity):raise ValueError('Invalid job')
    folder=root/'artifacts/phase1c'/identity
    job=read(folder/'job.json')
    metrics={'schema_version':'spacelens.phase1c/1.0','operation':job['operation'],
        'stages':[],'ground_truth_accuracy':None,'profile':'single-rgb-dino640-sam1024-sd512-25steps-seed42'}
    def update(stage):
        job.update(status='running',stage=stage);write(folder/'job.json',job)
    try:
        config_path=Path(__file__).resolve().parents[3]/'configs/defurnishing.json'
        config=read(config_path)
        metrics['config_sha256']=digest(config_path)
        if job['operation']=='segment':
            path=store.input(job['request']['input_id'])['path']
            metrics['source_sha256']=digest(path)
            with Image.open(path) as raw:
                metrics['original_size']=list(ImageOps.exif_transpose(raw).size)
                image=ImageOps.exif_transpose(raw).convert('RGB')
            image.thumbnail((1280,1280),Image.Resampling.LANCZOS)
        else:
            parent=job['request']['segmentation_id']
            if not ID.fullmatch(parent):raise ValueError('Invalid parent')
            image=Image.open(root/'artifacts/phase1c'/parent/'input.png').convert('RGB')
        image.save(folder/'input.png')
        metrics['working_size']=list(image.size)
        metrics['working_input_sha256']=digest(folder/'input.png')
        with gpu_lease(root):
            if not torch.cuda.is_available():raise RuntimeError('CUDA unavailable;no mock output')
            metrics['gpu']=torch.cuda.get_device_name()
            update('Loading verified local models')
            if job['operation']=='segment':detect(root,config,image,folder,job['request'],metrics,update)
            elif job['operation']=='suggest':
                model=job['request'].get('model','smolvlm')
                if model=='smolvlm':
                    from ml.defurnishing.background_vlm import suggest
                    objects=read(root/'artifacts/phase1c'/job['request']['segmentation_id']/'objects.json')
                    suggest(root,image,objects,job['request']['selected_ids'],metrics,update)
                else:
                    from ml.defurnishing.advanced_models import suggest
                    suggest(root,model,image,folder,job['request']['selected_ids'],metrics,update)
            else:remove(root,config,image,folder,job['request'],metrics,update)
        job.update(status='completed',stage='Completed')
    except Exception as error:
        job.update(status='failed',stage='Failed',error=type(error).__name__+': '+str(error))
        traceback.print_exc()
        raise
    finally:
        native=job['operation']=='suggest' and job['request'].get('model')=='qwen4b'
        metrics.update(total_worker_seconds=time.perf_counter()-start,
            peak_gpu_allocated_bytes=None if native else max((s.get('gpu_peak_allocated_bytes',0) for s in metrics['stages']),default=0),
            timing_scope='Worker imports,input normalization,queue,hash/model loading,inference,image exports;no3D')
        if (folder/'result.png').is_file():metrics['output_bytes']=(folder/'result.png').stat().st_size
        write(folder/'metrics.json',metrics);write(folder/'job.json',job)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root',type=Path,required=True);parser.add_argument('--job-id',required=True)
    args=parser.parse_args();run(args.data_root.resolve(),args.job_id)
