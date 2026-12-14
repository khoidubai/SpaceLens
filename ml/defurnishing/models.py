"""Approved pretrained components, loaded sequentially from verified local files."""
import gc
import hashlib
import json
import time

import cv2
import numpy as np
from PIL import Image
import torch

FURNITURE = ('bed', 'chair', 'sofa', 'table', 'cabinet', 'shelf', 'desk', 'armchair',
             'seat', 'plant', 'pillow', 'cushion', 'television', 'tv', 'monitor',
             'computer', 'lamp', 'rug', 'curtain', 'book', 'bottle', 'box', 'bag',
             'clothes', 'blanket', 'painting', 'picture', 'fan', 'refrigerator')
PROMPT = ' . '.join(FURNITURE) + ' .'


def verified_path(root, model):
    path = root / model['local_path']
    record = json.loads((path / 'verified-files.json').read_text())
    if record['revision'] != model['revision']:
        raise ValueError('Wrong local model revision')
    for item in record['files']:
        target = path / item['path']
        with target.open('rb') as stream:
            actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if actual != item['sha256']:
            raise ValueError('Local checkpoint/config corruption: ' + item['path'])
    return path


def release():
    gc.collect()
    torch.cuda.empty_cache()
    torch.cuda.synchronize()


def load_checked(cls, path):
    model, diagnostics = cls.from_pretrained(path, local_files_only=True, output_loading_info=True)
    if any(diagnostics.get(key) for key in ('missing_keys', 'unexpected_keys', 'mismatched_keys', 'error_msgs')):
        raise ValueError('Pretrained state did not load exactly: ' + cls.__name__)
    return model.eval().to('cuda')


class Stage:
    def __init__(self, name, records, update):
        self.name, self.records, self.update = name, records, update

    def __enter__(self):
        release()
        torch.cuda.reset_peak_memory_stats()
        self.start = time.perf_counter()
        self.record = {'stage': self.name, 'status': 'running', 'inference_seconds': 0.0}
        self.records.append(self.record)
        self.update(self.name)
        return self

    def inference_start(self):
        torch.cuda.synchronize()
        self.tick = time.perf_counter()

    def inference_end(self):
        torch.cuda.synchronize()
        self.record['inference_seconds'] += time.perf_counter() - self.tick

    def __exit__(self, kind, error, tb):
        torch.cuda.synchronize()
        self.record.update(status='failed' if kind else 'completed',
            total_seconds=time.perf_counter() - self.start,
            gpu_peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            gpu_peak_reserved_bytes=torch.cuda.max_memory_reserved())
        if error:
            self.record['error'] = type(error).__name__ + ': ' + str(error)


def segment(root, config, views, records, update):
    from transformers import (AutoImageProcessor, AutoModelForSemanticSegmentation,
                              AutoProcessor, AutoModelForZeroShotObjectDetection,
                              Sam2Model, Sam2Processor)
    profile = config['profile']
    with Stage('SegFormer architecture semantics', records, update) as stage:
        start = time.perf_counter()
        path = verified_path(root, config['models']['semantic'])
        processor = AutoImageProcessor.from_pretrained(path, local_files_only=True)
        model = load_checked(AutoModelForSemanticSegmentation, path)
        stage.record['loading_and_verification_seconds'] = time.perf_counter() - start
        label_names = model.config.id2label
        for view in views:
            stage.inference_start()
            inputs = processor(images=view['image'], return_tensors='pt',
                               size={'height': profile['segmentation_size'], 'width': profile['segmentation_size']}).to('cuda')
            with torch.inference_mode():
                output = model(**inputs)
                logits = torch.nn.functional.interpolate(output.logits, size=view['depth'].shape,
                                                         mode='bilinear', align_corners=False)
                confidence, labels = logits.softmax(1).max(1)
            view['semantic'] = labels[0].cpu().numpy().astype(np.uint8)
            view['semantic_confidence'] = confidence[0].cpu().numpy()
            stage.inference_end()
            del inputs, output, logits, confidence, labels
        del model, processor
    release()
    with Stage('GroundingDINO furniture detection', records, update) as stage:
        start = time.perf_counter()
        path = verified_path(root, config['models']['dino'])
        processor = AutoProcessor.from_pretrained(path, local_files_only=True)
        model = load_checked(AutoModelForZeroShotObjectDetection, path)
        stage.record['loading_and_verification_seconds'] = time.perf_counter() - start
        for view in views:
            stage.inference_start()
            inputs = processor(images=view['image'], text=PROMPT, return_tensors='pt',
                               size={'shortest_edge': profile['detection_size'], 'longest_edge': 1024}).to('cuda')
            with torch.inference_mode():
                output = model(**inputs)
            found = processor.post_process_grounded_object_detection(output, inputs.input_ids,
                threshold=profile['box_threshold'], text_threshold=profile['text_threshold'],
                target_sizes=[view['depth'].shape])[0]
            order = found['scores'].argsort(descending=True)[:profile['max_boxes']].cpu().tolist()
            labels = found.get('text_labels', found.get('labels'))
            view['detections'] = [{'box': found['boxes'][i].cpu().tolist(),
                'score': float(found['scores'][i]), 'label': str(labels[i])} for i in order]
            stage.inference_end()
            del inputs, output, found
        del model, processor
    release()
    with Stage('SAM2.1 furniture masks', records, update) as stage:
        start = time.perf_counter()
        path = verified_path(root, config['models']['sam'])
        processor = Sam2Processor.from_pretrained(path, local_files_only=True)
        model = load_checked(Sam2Model, path)
        stage.record['loading_and_verification_seconds'] = time.perf_counter() - start
        for view in views:
            stage.inference_start()
            mask = np.zeros_like(view['depth'], dtype=bool)
            for detection in view['detections']:
                inputs = processor(images=view['image'], input_boxes=[[detection['box']]], return_tensors='pt').to('cuda')
                with torch.inference_mode(), torch.autocast('cuda', dtype=torch.bfloat16):
                    output = model(**inputs, multimask_output=False)
                predicted = processor.post_process_masks(output.pred_masks.float().cpu(), inputs['original_sizes'])[0]
                candidate = predicted.numpy().reshape((-1, *mask.shape))[0].astype(bool)
                # Reject a prompted object that unexpectedly swallows most of the photograph.
                if candidate.mean() < .75:
                    mask |= candidate
                detection['mask_pixels'] = int(candidate.sum())
                detection['accepted_mask'] = bool(candidate.mean() < .75)
                del inputs, output, predicted
            semantic_furniture = [i for i, name in label_names.items()
                if any(word in name.lower().split(',')[0].split() for word in FURNITURE)]
            mask |= np.isin(view['semantic'], semantic_furniture) & (view['semantic_confidence'] > .55)
            protected_ids = [i for i, name in label_names.items() if name.lower() in
                {'door', 'windowpane', 'column', 'ceiling', 'stairs', 'stairway', 'fireplace'}]
            protected = np.isin(view['semantic'], protected_ids) & (view['semantic_confidence'] > .65)
            mask = cv2.dilate(mask.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~protected
            if mask.mean() > .9:
                raise ValueError('Furniture mask covers >90%; architecture preservation needs review')
            view['mask'], view['protected'] = mask, protected
            stage.inference_end()
        del model, processor
    release()
    return {str(key): value for key, value in label_names.items()}


def inpaint(root, config, views, records, update):
    from diffusers import ControlNetModel, StableDiffusionControlNetInpaintPipeline
    p = config['profile']
    with Stage('SD1.5 + Canny ControlNet appearance', records, update) as stage:
        start = time.perf_counter()
        base = verified_path(root, config['models']['inpaint'])
        control = verified_path(root, config['models']['control'])
        controlnet = ControlNetModel.from_pretrained(control, torch_dtype=torch.float16,
            variant='fp16', use_safetensors=True, local_files_only=True)
        pipe = StableDiffusionControlNetInpaintPipeline.from_pretrained(base, controlnet=controlnet,
            torch_dtype=torch.float16, variant='fp16', use_safetensors=True, local_files_only=True)
        pipe.enable_model_cpu_offload()
        pipe.enable_vae_slicing()
        pipe.set_progress_bar_config(disable=True)
        stage.record['loading_and_verification_seconds'] = time.perf_counter() - start
        for index, view in enumerate(views):
            stage.inference_start()
            w, h = view['image'].size
            scale = p['diffusion_long_edge'] / max(w, h)
            size = (max(64, round(w * scale / 8) * 8), max(64, round(h * scale / 8) * 8))
            image = view['image'].resize(size, Image.Resampling.LANCZOS)
            mask = Image.fromarray((view['mask'] * 255).astype(np.uint8)).resize(size, Image.Resampling.NEAREST)
            guide = Image.fromarray(view['edges']).convert('RGB').resize(size, Image.Resampling.NEAREST)
            if view['mask'].any():
                generated = pipe(prompt=view.get('inpaint_prompt', 'an empty unfurnished room, bare floor and walls, continuous architectural surfaces, no furniture'),
                    negative_prompt=view.get('negative_prompt', 'furniture, chair, sofa, table, bed, cabinet, objects, people, warped walls, extra windows'),
                    image=image, mask_image=mask, control_image=guide, height=size[1], width=size[0],
                    generator=torch.Generator('cpu').manual_seed(p['seed'] + index),
                    num_inference_steps=p['steps'], guidance_scale=p['guidance_scale'],
                    controlnet_conditioning_scale=p['controlnet_conditioning_scale']).images[0]
                # Exact original pixels outside the removal mask are retained.
                view['clean_rgb'] = np.where(view['mask'][..., None],
                    np.array(generated.resize((w, h), Image.Resampling.LANCZOS)), np.array(view['image']))
            else:
                view['clean_rgb'] = np.array(view['image'])
            view['diffusion_size'] = list(size)
            stage.inference_end()
        del pipe, controlnet
    release()
