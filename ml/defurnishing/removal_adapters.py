"""Isolated pretrained image/mask removal adapters; no synthetic fallback."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

PINS={'lama':('LaMa','786f5936b27fb3dacd2b1ad799e4de968ea697e7'),
      'powerpaint':('PowerPaint','5b4c3d52291709fcec2a1870d987da693fd3549c')}


def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def vendor(root,kind,metrics):
    name,pin=PINS[kind];path=root/'.cache/vendor'/name
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=path,text=True).strip()!=pin:raise ValueError('Unexpected official source revision')
    if subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=path,text=True).strip():raise ValueError('Modified official vendor')
    metrics['source_revision']=pin
    sys.path.insert(0,str(path))
    return path


def weights(root,kind,metrics):
    folder=root/('models/lama' if kind=='lama' else 'models/powerpaint-v2-1')
    manifest=json.loads((folder/'verified-files.json').read_text(encoding='utf-8'))
    for item in manifest['files']:
        if digest(folder/item['path'])!=item['sha256']:raise ValueError('Model file SHA mismatch')
    metrics['weights_manifest_sha256']=digest(folder/'verified-files.json')
    return folder


def run_lama(root,image,mask,metrics,update):
    import numpy as np
    import torch
    from omegaconf import OmegaConf
    from PIL import Image
    from ml.defurnishing.models import Stage,release
    with Stage('LaMa big-lama FP32',metrics['stages'],update) as stage:
        start=time.perf_counter();vendor(root,'lama',metrics);folder=weights(root,'lama',metrics)/'extracted/big-lama'
        from saicinpainting.training.modules.ffc import FFCResNetGenerator
        config=OmegaConf.load(folder/'config.yaml')
        params=OmegaConf.to_container(config.generator,resolve=True);params.pop('kind')
        model=FFCResNetGenerator(**params)
        from collections import defaultdict
        from typing import Any
        from omegaconf import DictConfig,ListConfig
        from omegaconf.base import Metadata,ContainerMetadata
        from omegaconf.nodes import AnyNode
        from pytorch_lightning.callbacks import ModelCheckpoint
        metadata_types=[defaultdict,list,int,dict,Any,DictConfig,ListConfig,Metadata,ContainerMetadata,AnyNode,ModelCheckpoint]
        with torch.serialization.safe_globals(metadata_types):
            state=torch.load(folder/'models/best.ckpt',map_location='cpu',weights_only=True)
        metrics['legacy_metadata_allowlist']=[getattr(t,'__module__','')+'.'+getattr(t,'__name__',str(t)) for t in metadata_types]
        generator={k.removeprefix('generator.'):v for k,v in state['state_dict'].items() if k.startswith('generator.')}
        metrics['strict_loading']=str(model.load_state_dict(generator,strict=True))
        metrics['excluded_training_keys']=sum(not k.startswith('generator.') for k in state['state_dict'])
        del state,generator
        model.eval().to('cuda',dtype=torch.float32)
        stage.record['loading_and_verification_seconds']=time.perf_counter()-start
        rgb=torch.from_numpy(np.array(image)).permute(2,0,1)[None].float().to('cuda')/255
        binary=torch.from_numpy(np.array(mask)>0)[None,None].float().to('cuda')
        stage.inference_start()
        with torch.inference_mode():prediction=model(torch.cat([rgb*(1-binary),binary],dim=1))
        if not torch.isfinite(prediction).all():raise ValueError('Nonfinite LaMa prediction')
        torch.cuda.synchronize()
        result=Image.fromarray(np.clip(prediction[0].permute(1,2,0).cpu().numpy()*255,0,255).astype(np.uint8))
        stage.inference_end();del model,rgb,binary,prediction
    release();return result


def run_powerpaint(root,image,mask,metrics,update):
    import numpy as np
    import torch
    from PIL import Image
    from diffusers import AutoencoderKL,UniPCMultistepScheduler
    from diffusers.pipelines.stable_diffusion.safety_checker import StableDiffusionSafetyChecker
    from transformers import CLIPTextModel,CLIPTextConfig,CLIPImageProcessor
    from safetensors.torch import load_model
    from ml.defurnishing.models import Stage,release,verified_path
    with Stage('PowerPaint v2.1 FP16',metrics['stages'],update) as stage:
        start=time.perf_counter();vendor(root,'powerpaint',metrics);folder=weights(root,'powerpaint',metrics)
        from powerpaint.models.BrushNet_CA import BrushNetModel
        from powerpaint.models.unet_2d_condition import UNet2DConditionModel
        from powerpaint.pipelines.pipeline_PowerPaint_Brushnet_CA import StableDiffusionPowerPaintBrushNetPipeline
        from powerpaint.utils.utils import TokenizerWrapper,add_tokens
        base=folder/'realisticVisionV60B1_v51VAE'
        unet,diagnostics=UNet2DConditionModel.from_pretrained(base/'unet',torch_dtype=torch.float16,local_files_only=True,output_loading_info=True)
        if any(diagnostics.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')):raise ValueError('Base UNet checkpoint mismatch')
        metrics['base_unet_loading']=diagnostics
        brushnet=BrushNetModel.from_unet(unet)
        brushnet.to(dtype=torch.float16)
        missing,unexpected=load_model(brushnet,folder/'PowerPaint_Brushnet/diffusion_pytorch_model.safetensors',strict=True)
        if missing or unexpected:raise ValueError('BrushNet checkpoint mismatch')
        text=CLIPTextModel(CLIPTextConfig.from_pretrained(base/'text_encoder',local_files_only=True))
        tokenizer=TokenizerWrapper(from_pretrained=str(base/'tokenizer'),local_files_only=True)
        add_tokens(tokenizer=tokenizer,text_encoder=text,placeholder_tokens=['P_ctxt','P_shape','P_obj'],initialize_tokens=['a','a','a'],num_vectors_per_token=10)
        state=torch.load(folder/'PowerPaint_Brushnet/pytorch_model.bin',map_location='cpu',weights_only=True)
        if 'text_model.embeddings.position_ids' in state:
            embedding=text.text_model.embeddings
            if not torch.equal(embedding.position_ids,state['text_model.embeddings.position_ids']):raise ValueError('Unexpected learned-text position IDs')
            embedding.register_buffer('position_ids',embedding.position_ids,persistent=True)
            metrics['text_compatibility']='Preserve exact legacy position_ids buffer as persistent;no checkpoint keys discarded'
        metrics['strict_loading']={'brushnet':'All keys matched','learned_text':str(text.load_state_dict(state,strict=True))};del state
        text.to(dtype=torch.float16)
        auxiliary=verified_path(root,{'local_path':'models/defurnishing/inpaint','revision':'8a4288a76071f7280aedbdb3253bdb9e9d5d84bb'})
        safety=StableDiffusionSafetyChecker.from_pretrained(auxiliary/'safety_checker',variant='fp16',torch_dtype=torch.float16,local_files_only=True)
        safety.to('cuda')
        pipe=StableDiffusionPowerPaintBrushNetPipeline(
            vae=AutoencoderKL.from_pretrained(base/'vae',torch_dtype=torch.float16,local_files_only=True),
            text_encoder=CLIPTextModel.from_pretrained(base/'text_encoder',torch_dtype=torch.float16,local_files_only=True),
            text_encoder_brushnet=text,tokenizer=tokenizer,unet=unet,brushnet=brushnet,
            scheduler=UniPCMultistepScheduler.from_pretrained(base/'scheduler',local_files_only=True),
            safety_checker=safety,feature_extractor=CLIPImageProcessor.from_pretrained(auxiliary/'feature_extractor',local_files_only=True),requires_safety_checker=True)
        pipe.model_cpu_offload_seq='text_encoder->text_encoder_brushnet->brushnet->unet->vae'
        pipe.enable_model_cpu_offload();pipe.enable_vae_slicing();pipe.set_progress_bar_config(disable=True)
        metrics['offload']='Explicit component sequence includes learned text+BrushNet;no subsequent pipe.to(cuda)'
        stage.record['loading_and_verification_seconds']=time.perf_counter()-start
        init=np.array(image).copy();init[np.array(mask)>0]=0
        stage.inference_start()
        prediction=pipe(promptA=' P_ctxt',promptB=' P_ctxt',promptU='',negative_promptA=' P_obj',negative_promptB=' P_obj',negative_promptU='',
            tradoff=1.,tradoff_nag=1.,image=Image.fromarray(init),mask=mask.convert('RGB'),
            width=image.width,height=image.height,num_inference_steps=35,guidance_scale=7.5,brushnet_conditioning_scale=1.,
            generator=torch.Generator('cuda').manual_seed(73))
        stage.inference_end();result=prediction.images[0]
        metrics['safety_flags']=prediction.nsfw_content_detected
        del pipe,unet,brushnet,text,safety,prediction
    release();return result


def infer(root,kind,image,mask,metrics,update):
    return {'lama':run_lama,'powerpaint':run_powerpaint}[kind](root,image,mask,metrics,update)
