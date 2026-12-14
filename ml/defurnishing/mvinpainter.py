"""Pinned MVInpainter-F inference; keeps real views and the edited reference distinct."""
import gc
import hashlib
import json
from pathlib import Path
import subprocess
import shutil
import sys
import time

import numpy as np
from PIL import Image
import torch


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def letterbox(image, size, mask=False):
    w, h = image.size
    scale = min(size / w, size / h)
    width, height = max(1, round(w * scale)), max(1, round(h * scale))
    x, y = (size - width) // 2, (size - height) // 2
    canvas = Image.new('L' if mask else 'RGB', (size, size), 0 if mask else (127, 127, 127))
    canvas.paste(image.resize((width, height), Image.Resampling.NEAREST if mask else Image.Resampling.LANCZOS), (x, y))
    return canvas, {'original_size': [w, h], 'content_box': [x, y, x + width, y + height], 'canvas_size': size}


def restore(image, transform):
    return image.crop(tuple(transform['content_box'])).resize(tuple(transform['original_size']), Image.Resampling.LANCZOS)


def pinned_vendor(root, config):
    vendor = root / config['source_local']
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=vendor, text=True).strip()
    if revision != config['source_revision']:
        raise ValueError('Unexpected MVInpainter source revision')
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=vendor, text=True).strip():
        raise ValueError('Pinned MVInpainter vendor must have no modified tracked files')
    runtime = root / '.cache/mvinpainter-compat/source-323d7f6c'
    runtime.mkdir(parents=True, exist_ok=True)
    for package in ('models', 'diffusion_pipelines', 'schedulers'):
        shutil.copytree(vendor / package, runtime / package, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    path = runtime / 'models/animatediff/animatediff_unet_models.py'
    original = path.read_bytes()
    code = original.decode()
    replacements = {
        'encoder_hidden_states[:, 1:, 1:-2]  #': 'encoder_hidden_states[:, 1:, 1:-2].clone()  #',
        'encoder_hidden_states[:, 1:, 1:-1]  #': 'encoder_hidden_states[:, 1:, 1:-1].clone()  #',
    }
    for before, after in replacements.items():
        if code.count(before) != 1:
            raise ValueError('Unexpected source for PyTorch overlap compatibility fix')
        code = code.replace(before, after)
    path.write_text(code, encoding='utf-8', newline='\n')
    (runtime / 'adaptation.json').write_text(json.dumps({'source_revision': revision,
        'path': 'models/animatediff/animatediff_unet_models.py',
        'original_sha256': hashlib.sha256(original).hexdigest(), 'modified_sha256': digest(path),
        'change': 'Clone RHS of two overlapping token shifts to preserve intended copy semantics on PyTorch2.7'}, indent=2) + '\n', encoding='utf-8', newline='\n')
    sys.path.insert(0, str(runtime))
    return vendor


def load_unet(base, checkpoint, vendor):
    from accelerate import init_empty_weights
    from omegaconf import OmegaConf
    from peft import LoraConfig
    from transformers import CLIPTextConfig, CLIPTokenizer
    from models.animatediff.animatediff_unet_models import AnimateDiffModel
    from models.prompt_clip import PromptCLIP
    cfg = OmegaConf.to_container(OmegaConf.load(checkpoint.parent.parent.parent / 'config.yaml'), resolve=True)
    architecture = json.loads((base / 'unet/config.json').read_text())
    architecture.update(_class_name='AnimateDiffModel',
        down_block_types=['CrossAttnDownBlock3D'] * 3 + ['DownBlock3D'],
        up_block_types=['UpBlock3D'] + ['CrossAttnUpBlock3D'] * 3)
    architecture.update(cfg['model_cfg']['add_model_cfg'])
    motion = OmegaConf.to_container(OmegaConf.load(vendor / 'configs/animatediff/inference-v3.yaml'), resolve=True)
    # All model tensors, including motion/text/LoRA, must come from the full released state.
    # No redundant base UNet or separate AnimateDiff weights are needed when strict loading succeeds.
    with init_empty_weights():
        unet = AnimateDiffModel.from_config(architecture, **motion['unet_additional_kwargs'])
        unet.text_encoder = PromptCLIP(CLIPTextConfig.from_pretrained(base / 'text_encoder', local_files_only=True))
        prompt_length = cfg['model_cfg']['prompt_length']
        unet.text_encoder.text_model.embeddings.special_embedding = torch.nn.Embedding(prompt_length,
            unet.text_encoder.text_model.embeddings.special_embedding.embedding_dim)
        targets = {key.replace('.weight', '').replace('.bias', '') for key, _ in unet.named_parameters()
            if 'attentions' in key and 'temp_attentions' not in key
            and any(term in key for term in ('to_k', 'to_q', 'to_v', 'to_out.0'))}
        unet.add_adapter(LoraConfig(r=cfg['model_cfg']['lora_rank'], lora_alpha=cfg['model_cfg']['lora_rank'],
            init_lora_weights='gaussian', target_modules=list(targets)))
    state = torch.load(checkpoint, map_location='cpu', weights_only=True, mmap=True)
    diagnostics = unet.load_state_dict(state['module'], strict=True, assign=True)
    del state
    if any(p.is_meta for p in unet.parameters()):
        raise ValueError('Unrestored pretrained model parameter')
    tokenizer = CLIPTokenizer.from_pretrained(base / 'tokenizer', local_files_only=True)
    tokens = [f'<special-token{i}>' for i in range(prompt_length)]
    tokenizer.add_special_tokens({'additional_special_tokens': tokens})
    return unet.eval(), tokenizer, ' '.join(tokens), cfg, str(diagnostics)


def optical_flow(vendor, checkpoint, images, masks):
    """Official MMFlow RAFT/weights and the author's decoder, not substitute flow."""
    import torch.nn.functional as F
    from mmcv import Config
    from mmflow.models import build_flow_estimator
    from mmflow.models.decoders.raft_decoder import RAFTDecoder
    # The released decoder changes output packaging only: final flow tensor stays on GPU.
    import importlib.util
    location = vendor / 'check_points/mmflow/raft_decoder.py'
    spec = importlib.util.spec_from_file_location('mmflow.models.decoders.mv_raft_decoder', location)
    module = importlib.util.module_from_spec(spec)
    from mmflow.models.builder import DECODERS
    saved = DECODERS.module_dict.pop('RAFTDecoder')
    try:
        spec.loader.exec_module(module)
        cfg = Config.fromfile(str(vendor / 'check_points/mmflow/configs/raft/raft_8x2_100k_mixed_368x768.py'))
        model = build_flow_estimator(cfg.model)
    finally:
        DECODERS.module_dict['RAFTDecoder'] = saved
    state = torch.load(checkpoint, map_location='cpu', weights_only=True)
    model.load_state_dict(state['state_dict'], strict=True)
    del state
    model.eval().to('cuda')
    # Exact get_flow convention: original RGB[-1,1] -> BGR, later view -> preceding view.
    data = torch.stack([torch.from_numpy(np.array(image)).permute(2, 0, 1) for image in images]).float().to('cuda') / 127.5 - 1
    mask = torch.from_numpy(masks).float().unsqueeze(1).to('cuda')
    if data.shape[-2] > 256:
        data = F.interpolate(data, size=(256, 256), mode='bicubic')
        mask = F.interpolate(mask, size=(256, 256), mode='area')
        mask[mask > 0] = 1
    inputs = torch.cat([data[1:].flip(1), data[:-1].flip(1)], dim=1)
    with torch.inference_mode(), torch.autocast('cuda'):
        flow = model(inputs, test_mode=True)
    if not isinstance(flow, torch.Tensor):
        raise ValueError('Official tensor-returning RAFT decoder was not used')
    flow = flow.permute(0, 3, 1, 2).float() * (1 - mask[1:])
    flow = torch.cat([flow, mask[1:]], dim=1).permute(1, 0, 2, 3).unsqueeze(0).cpu()
    del model, inputs, data, mask
    gc.collect(); torch.cuda.empty_cache()
    return flow


def infer(root, config, images, masks, reference, output, report, update):
    from diffusers import AutoencoderKL, DDIMScheduler
    from diffusers.pipelines.stable_diffusion.safety_checker import StableDiffusionSafetyChecker
    from transformers import CLIPImageProcessor
    from ml.defurnishing.models import Stage, release, verified_path
    vendor = pinned_vendor(root, config)
    report['pytorch_compatibility'] = json.loads((root / '.cache/mvinpainter-compat/source-323d7f6c/adaptation.json').read_text())
    from ml.defurnishing.mmflow_compat import prepare
    report['mmflow_import_adaptation'] = prepare(root)
    from diffusion_pipelines.pipeline_stable_diffusion_3d_inpaint import StableDiffusionInpaint3DPipeline
    p = config['profile']
    if p['precision'] != 'fp16' or p['image_size'] != 256:
        raise ValueError('This adapter implements only the explicit F256/fp16 profile')
    if len(images) != p['frame_count'] or len(images) < 2:
        raise ValueError('Images must match the explicitly named multi-view profile')
    if len({digest(path) for path in images}) != len(images):
        raise ValueError('Repeated photographs are not independent views')
    padded, transforms, full_images, padded_masks = [], [], [], []
    for index, (path, mask_path) in enumerate(zip(images, masks)):
        image = Image.open(path).convert('RGB'); mask = Image.open(mask_path).convert('L')
        if mask.size != image.size:
            raise ValueError('Image/mask geometry differs')
        boxed, transform = letterbox(image, p['image_size'])
        boxed_mask, _ = letterbox(mask, p['image_size'], True)
        padded.append(boxed); full_images.append(image); transforms.append(transform)
        padded_masks.append(np.array(boxed_mask) > 0)
        boxed.save(output / f'input-{index:02d}.png'); boxed_mask.save(output / f'mask-{index:02d}.png')
    anchor = Image.open(reference).convert('RGB')
    report['reference_original_size'] = list(anchor.size)
    if anchor.size != full_images[0].size:
        w, h = full_images[0].size
        if abs(anchor.width / anchor.height - w / h) > 1e-4:
            raise ValueError('Reference must preserve first camera/image aspect and coordinates')
        anchor = anchor.resize((w, h), Image.Resampling.LANCZOS)
        report['reference_resampling'] = 'Explicit uniform resize of higher-resolution supplied reference to first-view coordinates'
    anchor_boxed, _ = letterbox(anchor, p['image_size'])
    anchor_boxed.save(output / 'reference.png')
    padded_masks = np.stack(padded_masks)
    padded_masks[0] = False
    report['input_transforms'] = transforms
    report['input_hashes'] = [{'image': digest(a), 'mask': digest(b)} for a, b in zip(images, masks)]
    report['reference_sha256'] = digest(reference)
    checkpoint_root = root / config['checkpoint_local']
    verification = json.loads((checkpoint_root / 'verified-files.json').read_text())
    if verification['weights_revision'] != config['weights_revision']:
        raise ValueError('MVInpainter checkpoint manifest revision differs')
    for item in verification['files']:
        if digest(checkpoint_root / item['path']) != item['sha256']:
            raise ValueError('MVInpainter artifact hash mismatch: ' + item['path'])
    checkpoints = sorted((checkpoint_root / 'extracted').rglob('mp_rank_00_model_states.pt'))
    if len(checkpoints) != 1:
        raise ValueError('One verified extracted full MVInpainter checkpoint required')
    # Preparation verifies full archive SHA; additionally record extracted tensor-state bytes.
    report['extracted_checkpoint_sha256'] = digest(checkpoints[0])
    with Stage('Official RAFT optical flow', report['stages'], update) as stage:
        stage.inference_start()
        flows = optical_flow(vendor, checkpoint_root / 'raft_8x2_100k_mixed_368x768.pth', padded, padded_masks)
        stage.inference_end()
        report['flow_shape'] = list(flows.shape)
        np.save(output / 'flows.npy', flows.numpy())
    release()
    with Stage('MVInpainter-F256', report['stages'], update) as stage:
        start = time.perf_counter()
        base_model = {'local_path': config['base_sd_path'], 'revision': '8a4288a76071f7280aedbdb3253bdb9e9d5d84bb'}
        base = verified_path(root, base_model)
        unet, tokenizer, prompt, cfg, diagnostics = load_unet(base, checkpoints[0], vendor)
        report['strict_checkpoint_loading'] = diagnostics
        unet.to('cuda', dtype=torch.float16)
        vae = AutoencoderKL.from_pretrained(base / 'vae', variant='fp16', torch_dtype=torch.float16, local_files_only=True).to('cuda')
        safety = StableDiffusionSafetyChecker.from_pretrained(base / 'safety_checker', variant='fp16', torch_dtype=torch.float16, local_files_only=True).to('cuda')
        extractor = CLIPImageProcessor.from_pretrained(base / 'feature_extractor', local_files_only=True)
        scheduler_options = {'rescale_betas_zero_snr': cfg.get('zerosnr', False)}
        # Released config predates optional repository scheduler keys. Missing/null
        # entries inherit the pinned SD scheduler instead of silently guessing values.
        for key in ('prediction_type', 'beta_schedule'):
            if cfg.get(key) is not None:
                scheduler_options[key] = cfg[key]
        scheduler = DDIMScheduler.from_pretrained(base / 'scheduler', local_files_only=True, **scheduler_options)
        report['scheduler'] = {key: getattr(scheduler.config, key) for key in
            ('prediction_type', 'beta_schedule', 'beta_start', 'beta_end', 'clip_sample', 'steps_offset')}
        pipe = StableDiffusionInpaint3DPipeline(vae=vae, text_encoder=unet.text_encoder, tokenizer=tokenizer,
            unet=unet, scheduler=scheduler, safety_checker=safety, feature_extractor=extractor, requires_safety_checker=True)
        pipe.set_progress_bar_config(disable=True)
        stage.record['loading_and_verification_seconds'] = time.perf_counter() - start
        init = np.stack([np.array(v) for v in padded]); init[0] = np.array(anchor_boxed)
        tensor = torch.from_numpy(init.copy()).permute(0, 3, 1, 2).float().to('cuda') / 255
        mask_tensor = torch.from_numpy(padded_masks).unsqueeze(1).float().to('cuda')
        torch.manual_seed(p['seed']); np.random.seed(p['seed'])
        stage.inference_start()
        with torch.inference_mode(), torch.autocast('cuda', dtype=torch.float16):
            prediction = pipe([prompt], tensor, mask_tensor, flows=flows.to('cuda'),
                n_frames_per_sequence=len(images), height=p['image_size'], width=p['image_size'],
                num_inference_steps=p['inference_steps'], cov_alpha=0.0, guidance_scale=p['guidance_scale'],
                generator=torch.Generator('cuda').manual_seed(p['seed']), output_type='np')
        stage.inference_end()
        report['safety_flags'] = prediction.nsfw_content_detected
        for index, result in enumerate(prediction.images):
            generated = Image.fromarray(np.clip(result * 255, 0, 255).astype(np.uint8))
            generated.save(output / f'generated-{index:02d}.png')
            restored = np.array(restore(generated, transforms[index]))
            actual_mask = np.array(Image.open(masks[index]).convert('L')) > 0
            final = np.where(actual_mask[..., None], restored, np.array(full_images[index])) if index else np.array(anchor)
            Image.fromarray(final).save(output / f'output-{index:02d}.png')
        del pipe, unet, vae, safety, prediction, tensor, mask_tensor
    release()
