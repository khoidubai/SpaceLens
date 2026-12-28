"""Sequential genuine GPU trials for authorized XL removal and Qwen VLM models."""
import argparse
import base64
import hashlib
import importlib.util
from io import BytesIO
import json
import os
from pathlib import Path
import re
import socket
import secrets
import subprocess
import sys
import threading
import time
import traceback
import urllib.request

SOURCE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SOURCE))
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',PYTHONUTF8='1')
INSTRUCTION=('Write one concise English inpainting instruction for removing all movable furniture from this room. '
    'Describe empty walls, floor and ceiling continuing visible surfaces and lighting. '
    'Do not request objects or decoration. Do not invent dimensions or openings. '
    'If hidden material is unknown omit it. Output only the prompt, in at most 70 words.')
INSTRUCTION_V2=('Write a positive image inpainting prompt describing this room after ALL furniture, wall art, decorations and loose objects are gone. '
    'Describe ONLY the final empty architectural room: visible wall, floor and ceiling colors/materials, perspective and lighting. '
    'Preserve existing windows, doors and structural elements. Do not list objects to remove. '
    'Do not invent dimensions or hidden materials. Output one English paragraph of at most 70 words, with no explanation.')
PROMPT=('Empty unfurnished room, bare walls, clean floor and ceiling, continuous surfaces, '
    'matching perspective and lighting, no furniture or loose objects. Context: The wall is orange.')

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(root,kind,metrics):
    folder=root/'models'/('phase1c007-'+kind)
    manifest=json.loads((folder/'verified-files.json').read_text(encoding='utf-8'))
    audit=json.loads((SOURCE/'research/experiments/phase1c-007/source-audit.json').read_text(encoding='utf-8'))
    if manifest['revision']!=audit[manifest['repository']]['revision']:raise ValueError('Unexpected checkpoint revision')
    for item in manifest['files']:
        if sha(folder/item['path'])!=item['sha256']:raise ValueError('Checkpoint hash mismatch')
    metrics.update(repository=manifest['repository'],revision=manifest['revision'],manifest_sha256=sha(folder/'verified-files.json'))
    return folder

def parameter_headers(pipe,folder,metrics):
    from safetensors import safe_open
    checks={}
    for name in ['unet','vae','text_encoder','text_encoder_2','image_prompt_encoder','postfuse_module']:
        if not hasattr(pipe,name):continue
        component=getattr(pipe,name)
        filename='diffusion_pytorch_model.fp16.safetensors' if name in {'unet','vae'} else 'model.fp16.safetensors'
        with safe_open(folder/name/filename,framework='pt',device='cpu') as weights:
            keys=set(weights.keys());parameters=dict(component.named_parameters())
            missing=set(parameters)-keys
            if missing:raise ValueError('Unrestored parameters: '+name+' '+str(sorted(missing)[:5]))
            for key,param in parameters.items():
                if list(param.shape)!=weights.get_slice(key).get_shape():raise ValueError('Parameter shape mismatch')
            checks[name]=dict(parameters_checked=len(parameters),unused_checkpoint_keys=len(keys-set(parameters)))
    metrics['parameter_header_checks']=checks

def torch_trial(args,image,mask,metrics,update):
    import torch
    from ml.defurnishing.models import Stage,release
    folder=verify(args.data_root,args.model,metrics)
    resize_label='short512' if args.resize_profile=='objectclear-short512' else f'long{args.resolution}'
    with Stage(args.model+f' explicit-{resize_label}-profile',metrics['stages'],update) as stage:
        start=time.perf_counter()
        if args.model=='qwen2b':
            from transformers import AutoProcessor,Qwen3VLForConditionalGeneration
            processor=AutoProcessor.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
            model,diagnostics=Qwen3VLForConditionalGeneration.from_pretrained(folder,torch_dtype=torch.bfloat16,
                attn_implementation='sdpa',local_files_only=True,trust_remote_code=False,output_loading_info=True)
            if any(diagnostics.get(k) for k in ['missing_keys','unexpected_keys','mismatched_keys','error_msgs']):raise ValueError('Qwen strict loading mismatch')
            model.eval().to('cuda')
            messages=[{'role':'user','content':[{'type':'image'},{'type':'text','text':INSTRUCTION}]}]
            prompt=processor.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
            inputs=processor(text=[prompt],images=[image],return_tensors='pt').to('cuda')
            metrics.update(instruction=INSTRUCTION,strict_loading=diagnostics,precision='bfloat16',image_grid=inputs['image_grid_thw'].tolist())
            stage.record['loading_seconds']=time.perf_counter()-start
            stage.inference_start()
            with torch.inference_mode():tokens=model.generate(**inputs,max_new_tokens=128,do_sample=False)
            stage.inference_end()
            text=processor.batch_decode(tokens[:,inputs['input_ids'].shape[1]:],skip_special_tokens=True)[0].strip()
            (args.output/'response.txt').write_text(text+'\n',encoding='utf-8')
            metrics.update(response=text,generated_tokens=int(tokens.shape[1]-inputs['input_ids'].shape[1]))
            del model,processor,inputs,tokens
        else:
            if args.model=='objectclear':
                vendor=args.data_root/'.cache/vendor/ObjectClear'
                pin='c052d91ecd8772744a5ab97527441c813ab83009'
                if subprocess.check_output(['git','rev-parse','HEAD'],cwd=vendor,text=True).strip()!=pin:raise ValueError('Wrong ObjectClear source')
                if subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=vendor,text=True).strip():raise ValueError('Modified ObjectClear source')
                sys.path.insert(0,str(vendor))
                original=vendor/'objectclear/pipelines/pipeline_objectclear.py'
                text=original.read_text(encoding='utf-8')
                old='        device = self.unet.device'
                if text.count(old)!=1:raise ValueError('Unexpected official device-selection source')
                compatible=args.output/'objectclear_compat.py'
                compatible.write_text(text.replace(old,'        device = self._execution_device'),encoding='utf-8')
                name='objectclear.pipelines.phase1c007_compat'
                spec=importlib.util.spec_from_file_location(name,compatible)
                module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
                ObjectClearPipeline=module.ObjectClearPipeline
                metrics.update(official_pipeline_sha256=sha(original),compatible_pipeline_sha256=sha(compatible),
                    compatibility_edit='device = self.unet.device -> device = self._execution_device')
                pipe=ObjectClearPipeline.from_pretrained_with_custom_modules(str(folder),torch_dtype=torch.float16,
                    variant='fp16',apply_attention_guided_fusion=True,local_files_only=True)
                metrics.update(source_revision=pin,attention_guided_fusion=True)
                prompt='remove the instance of object';kwargs=dict(guidance_scale=2.5)
            else:
                from diffusers import StableDiffusionXLInpaintPipeline
                pipe=StableDiffusionXLInpaintPipeline.from_pretrained(folder,torch_dtype=torch.float16,
                    variant='fp16',use_safetensors=True,local_files_only=True)
                prompt=PROMPT;kwargs=dict(guidance_scale=8.,strength=args.strength,negative_prompt='furniture,objects,people,extra windows,warped walls')
                if args.inpaint_task=='surfaces-v2':
                    prompt='Architectural photograph of an empty room, uninterrupted orange painted walls and neutral walls, continuous gray carpet, white ceiling panels, existing windows, natural daylight, same perspective, bare clean interior surfaces.'
                    kwargs['negative_prompt']='furniture,chair,desk,table,sofa,bed,cabinet,shelf,television,monitor,painting,decorations,loose objects,people,extra windows,warped walls'
            parameter_headers(pipe,folder,metrics)
            if args.model=='objectclear':
                # Custom VAE encode path changes dtype outside forward. Keep this
                # small component on CUDA while offloading the large encoders/UNet.
                pipe.model_cpu_offload_seq=pipe.model_cpu_offload_seq.replace('->vae','')
                pipe._exclude_from_cpu_offload=list(pipe._exclude_from_cpu_offload)+['vae']
                metrics['compatibility_profile']='objectclear-execution-device-vae-resident-cuda-v3'
            pipe.enable_model_cpu_offload();pipe.enable_vae_slicing();pipe.enable_vae_tiling();pipe.set_progress_bar_config(disable=True)
            metrics.update(precision='float16',cpu_offload_sequence=pipe.model_cpu_offload_seq,prompt=prompt,settings=kwargs,
                steps=args.steps,seed=73)
            stage.record['loading_seconds']=time.perf_counter()-start
            stage.inference_start()
            prediction=pipe(prompt=prompt,image=image,mask_image=mask,width=image.width,height=image.height,
                num_inference_steps=args.steps,generator=torch.Generator('cuda').manual_seed(73),**kwargs)
            stage.inference_end()
            prediction.images[0].save(args.output/'raw-model.png')
            metrics['native_output_bytes']=(args.output/'raw-model.png').stat().st_size
            del pipe,prediction
    release()

def llama_trial(args,image,metrics,update):
    folder=verify(args.data_root,'qwen4b',metrics)
    runtime=args.data_root/'.cache/tools'/('llama-b13742-'+args.native_backend)
    executables=list(runtime.rglob('llama-server.exe'))
    if len(executables)!=1:raise ValueError('Verified llama-server executable unavailable')
    record=json.loads((runtime/'verified-runtime.json').read_text(encoding='utf-8'))
    for item in record['files']:
        if sha(args.data_root/'.cache/downloads'/item['name'])!=item['sha256']:raise ValueError('Runtime release archive mismatch')
    for item in record.get('extracted_files',[]):
        if sha(runtime/item['path'])!=item['sha256']:raise ValueError('Runtime binary hash mismatch')
    with socket.socket() as check:check.bind(('127.0.0.1',8877))
    command=[str(executables[0]),'-m',str(folder/'Qwen3VL-4B-Instruct-Q4_K_M.gguf'),
        '--mmproj',str(folder/'mmproj-Qwen3VL-4B-Instruct-Q8_0.gguf'),'-ngl','99','-c','2048',
        '--host','127.0.0.1','--port','8877','--alias','local-qwen4b','--parallel','1','--no-warmup',
        '--device','Vulkan0' if args.native_backend=='vulkan' else 'CUDA0',
        '--mmproj-device','Vulkan0' if args.native_backend=='vulkan' else 'CUDA0',
        '--fit','off','--verbosity','4','--cors-origins','localhost']
    buffer=BytesIO();image.save(buffer,format='PNG')
    payload=dict(model='local-qwen4b',messages=[dict(role='user',content=[dict(type='text',text=INSTRUCTION),
        dict(type='image_url',image_url=dict(url='data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode()))])],
        max_tokens=128,temperature=0,stream=False)
    start=time.perf_counter()
    key=secrets.token_urlsafe(32)
    with (args.output/'native-worker.log').open('w',encoding='utf-8') as log:
        process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',
            env={**os.environ,'LLAMA_API_KEY':key},creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        def pump():
            for line in process.stdout:
                sanitized=line.replace(key,'<ephemeral-auth-redacted>')
                if 'data:image/' in sanitized:sanitized='<image payload omitted>\n'
                log.write(sanitized);log.flush()
        reader=threading.Thread(target=pump,daemon=True);reader.start()
        metrics['native_pid']=process.pid
        try:
            update('Loading official Q4 model in native '+args.native_backend+' runtime')
            while True:
                if process.poll() is not None:raise RuntimeError('llama-server exited during loading;see local native-worker.log')
                try:
                    with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8877/health',headers={'Authorization':'Bearer '+key}),timeout=2) as response:
                        if response.status==200:break
                except OSError:pass
                if time.perf_counter()-start>240:raise TimeoutError('Native model loading timeout')
                time.sleep(.5)
            metrics['loading_seconds']=time.perf_counter()-start
            update('Native Qwen4B inference')
            begin=time.perf_counter()
            request=urllib.request.Request('http://127.0.0.1:8877/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
            with urllib.request.urlopen(request,timeout=240) as response:result=json.load(response)
            text=result['choices'][0]['message']['content']
            metrics.update(inference_seconds=time.perf_counter()-begin,response=text,usage=result.get('usage'),
                timings=result.get('timings'),precision='Q4_K_M language model,Q8_0 vision projector',instruction=INSTRUCTION,
                gpu_peak_allocated_bytes=None,vram_scope='Sampled whole board;native GPU runtime,not PyTorch allocation',runtime_tag=record['tag'],native_backend=args.native_backend,native_fit='off',native_device='Vulkan0' if args.native_backend=='vulkan' else 'CUDA0')
            (args.output/'response.txt').write_text(text+'\n',encoding='utf-8')
        finally:
            if process.poll() is None:process.terminate()
            try:process.wait(timeout=15)
            except subprocess.TimeoutExpired:process.kill();process.wait()
            reader.join(timeout=5)
    native=(args.output/'native-worker.log').read_text(encoding='utf-8',errors='replace')
    offloaded=re.search(r'offloaded\s+(\d+)/(\d+) layers to GPU',native)
    metrics['native_gpu_offload_layers']=[int(x) for x in offloaded.groups()] if offloaded else None
    if not offloaded or int(offloaded.group(1))==0:raise RuntimeError('Native GPU offload not confirmed;no GPU support claim')
    metrics['gpu_log_lines']=[line.replace(str(args.data_root),'<data-root>') for line in native.splitlines() if re.search('CUDA|GPU|offload|buffer size',line,re.I)][:100]

def run(args):
    global INSTRUCTION
    if args.vlm_task=='empty-room-v2':INSTRUCTION=INSTRUCTION_V2
    start=time.perf_counter()
    from PIL import Image
    import numpy as np
    import psutil
    from services.api.lab.common import gpu_lease,write
    args.data_root=args.data_root.resolve();args.output=args.output.resolve()
    if args.output.exists() and any(args.output.iterdir()):raise FileExistsError('New output ID required')
    args.output.mkdir(parents=True,exist_ok=True)
    if args.case=='tv':case=args.data_root/'artifacts/phase1c-removal-pilots/cases/desk-tv20';maskname='mask20.png'
    else:case=args.data_root/'artifacts/phase1c/82fdfe576a82484294228f9a9631f4be';maskname='removal-mask.png'
    image=Image.open(case/('input.png')).convert('RGB');mask=Image.open(case/maskname).convert('L')
    image.save(args.output/'input.png');mask.save(args.output/'mask20.png')
    scale=args.resolution/max(image.size);size=tuple(max(64,round(x*scale/8)*8) for x in image.size)
    small=image.resize(size,Image.Resampling.LANCZOS);smallmask=mask.resize(size,Image.Resampling.NEAREST)
    if args.resize_profile=='objectclear-short512':
        if args.model!='objectclear':raise ValueError('Official short-side profile is ObjectClear-only')
        scale=min(1.,512/min(image.size))
        size=tuple((int(x*scale)+15)//16*16 for x in image.size)
        small=image.resize(size,Image.Resampling.BICUBIC);smallmask=mask.resize(size,Image.Resampling.NEAREST)
    metrics=dict(runner_sha256=sha(Path(__file__)),source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,text=True).strip(),model=args.model,case=args.case,status='running',stages=[],accuracy=None,input_sha256=sha(case/'input.png'),
        mask_sha256=sha(case/maskname),mask_expansion_working_pixels=20,mask_fraction=float((np.array(mask)>0).mean()),working_size=list(image.size),inference_size=list(size),
        profile=f'{args.model}-long{args.resolution}-steps{args.steps}-v1',vlm_mask_ignored=args.model.startswith('qwen'),vlm_task=args.vlm_task if args.model.startswith('qwen') else None,inpaint_task=args.inpaint_task if args.model=='sdxl' else None)
    metrics['resize_profile']=args.resize_profile
    if args.resize_profile=='objectclear-short512':metrics['profile']=f'objectclear-short512-steps{args.steps}-compat-v3'
    stop=threading.Event();samples=dict(sampled_board_peak_bytes=0,peak_total_rss_bytes=0)
    def monitor():
        own=psutil.Process()
        while not stop.is_set():
            try:
                rss=own.memory_info().rss
                for child in own.children(recursive=True):
                    try:rss+=child.memory_info().rss
                    except psutil.Error:pass
                samples['peak_total_rss_bytes']=max(samples['peak_total_rss_bytes'],rss)
                result=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True,timeout=5,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                samples['sampled_board_peak_bytes']=max(samples['sampled_board_peak_bytes'],int(result.strip().splitlines()[0])*1024**2)
            except (OSError,ValueError,subprocess.SubprocessError,psutil.Error):pass
            stop.wait(.5)
    def update(stage):
        print(stage,flush=True);write(args.output/'progress.json',dict(stage=stage,elapsed_seconds=time.perf_counter()-start))
    thread=threading.Thread(target=monitor,daemon=True);thread.start()
    try:
        with gpu_lease(args.data_root):
            if args.model=='qwen4b':llama_trial(args,small,metrics,update)
            else:torch_trial(args,small,smallmask,metrics,update)
            if not args.model.startswith('qwen'):
                raw=Image.open(args.output/'raw-model.png').convert('RGB').resize(image.size,Image.Resampling.LANCZOS)
                rgb=np.array(image);binary=np.array(mask)>0
                result=np.where(binary[...,None],np.array(raw),rgb)
                assert np.array_equal(result[~binary],rgb[~binary])
                Image.fromarray(result).save(args.output/'result.png')
                metrics.update(outside_mask_preserved=True,output_bytes=(args.output/'result.png').stat().st_size)
        metrics['status']='completed'
    except Exception as error:
        metrics.update(status='failed',error=(type(error).__name__+': '+str(error)).replace(str(args.data_root),'<data-root>').replace(str(SOURCE),'<source-root>'))
        traceback.print_exc();raise
    finally:
        stop.set();thread.join(timeout=6)
        metrics.update(samples,total_worker_seconds=time.perf_counter()-start,
            timing_scope='Worker imports,verification,queue,model loading,inference,exports;native request includes image encoding/decoding',
            board_scope='Whole GPU sampled0.5s+query overhead,includes desktop/background;can miss spikes')
        write(args.output/'metrics.json',metrics)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--model',choices=['objectclear','sdxl','qwen2b','qwen4b'],required=True)
    p.add_argument('--case',choices=['tv','all'],default='tv');p.add_argument('--resolution',type=int,choices=[384,512,768,1024],default=512)
    p.add_argument('--resize-profile',choices=['common-long-edge','objectclear-short512'],default='common-long-edge')
    p.add_argument('--inpaint-task',choices=['empty-room-v1','surfaces-v2'],default='empty-room-v1');p.add_argument('--strength',type=float,choices=[.99,1.],default=.99);p.add_argument('--vlm-task',choices=['remove-v1','empty-room-v2'],default='remove-v1');p.add_argument('--steps',type=int,default=20);p.add_argument('--native-backend',choices=['cuda124','vulkan'],default='cuda124')
    run(p.parse_args())
