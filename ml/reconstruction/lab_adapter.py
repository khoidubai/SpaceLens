"""Real pretrained adapters for explicit benchmark configurations; no OOM fallback."""
import gc
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np


def unproject(depth, intrinsic):
    h, w = depth.shape
    y, x = np.indices((h, w), dtype=np.float32)
    rays = np.stack([x, y, np.ones_like(x)], -1) @ np.linalg.inv(intrinsic).T
    return rays * depth[..., None]


class LabAdapter:
    def __init__(self, root, spec, config):
        import torch
        self.root, self.spec, self.config, self.torch = Path(root), spec, config, torch
        self.loop = None
        source = self.root / spec['source_dir']
        if subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source, text=True).strip() != spec['source_revision']:
            raise ValueError('Official source revision differs from pinned registry')
        path = self.root / spec['checkpoint_path']
        family = spec['family']
        if family == 'moge2':
            from .moge2 import MoGe2Adapter
            self.owner = MoGe2Adapter(path, source, expected_revision=spec['source_revision'])
            self.model = self.owner.model
        elif family == 'mapanything':
            from .mapanything import MapAnythingAdapter
            self.owner = MapAnythingAdapter(self.root, json.loads((self.root / 'configs/mapanything.json').read_text(encoding='utf-8')))
            self.model = self.owner.model
        elif family == 'da3':
            sys.path.insert(0, str(source / 'src'))
            from depth_anything_3.cfg import create_object, load_config
            from depth_anything_3.registry import MODEL_REGISTRY
            from depth_anything_3.utils.io.input_processor import InputProcessor
            from depth_anything_3.utils.io.output_processor import OutputProcessor
            from safetensors.torch import load_model
            # Exact native network/processors used by the public API. The API
            # eagerly imports optional COLMAP/3DGS/video exporters; this lab uses
            # its own observed-geometry exporter instead. No checkpoint keys drop.
            native = torch.nn.Module()
            native.model = create_object(load_config(MODEL_REGISTRY[spec['id']]))
            load_model(native, str(path), strict=True)
            self.model = native.eval().to('cuda')
            self.da_input, self.da_output = InputProcessor(), OutputProcessor()
        elif family == 'pi3x':
            sys.path.insert(0, str(source))
            from pi3.models.pi3x import Pi3X
            from safetensors.torch import load_model
            self.model = Pi3X().eval()
            load_model(self.model, str(path), strict=True)
            # Official RGB-only path removes unused condition encoders after strict load.
            self.model.disable_multimodal()
            self.model = self.model.to('cuda')
        else:
            raise ValueError('No executable adapter for ' + family)
        if config.get('optimization') == 'loop-map-v1':
            loop_source = self.root / '.cache/vendor/loop-vggt'
            if subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=loop_source, text=True).strip() != '6d23a27341ff3c8313f9cf477a07ed3d7730d589':
                raise ValueError('LoopVGGT source mismatch')
            sys.path.insert(0, str(loop_source))
            from looped_inference.mapanything_pair_wrapper import MapAnythingPairEulerLoop
            self.loop = MapAnythingPairEulerLoop(self.model.info_sharing, 2, 3, stages=2).attach()
        self.parameter_count = sum(parameter.numel() for parameter in self.model.parameters())
        torch.cuda.synchronize()

    def predict(self, paths):
        torch, cfg, family = self.torch, self.config, self.spec['family']
        start = time.perf_counter()
        resolution, precision = cfg['resolution'], cfg['precision']
        dtype = {'bf16': torch.bfloat16, 'fp16': torch.float16, 'fp32': torch.float32}[precision]
        if family == 'moge2':
            from .pipeline import load_rgb
            rgb, _ = load_rgb(paths[0], resolution)
            image = torch.from_numpy(rgb).permute(2, 0, 1).float().to('cuda') / 255
            prepared = image
        elif family == 'mapanything':
            from mapanything.utils.image import load_images
            prepared = load_images([str(p) for p in paths], resize_mode='longest_side', size=resolution)
        elif family == 'da3':
            from PIL import Image, ImageOps
            oriented = []
            for path in paths:
                with Image.open(path) as image: oriented.append(np.asarray(ImageOps.exif_transpose(image).convert('RGB')))
            prepared, _, _ = self.da_input(oriented, None, None, resolution, 'upper_bound_resize')
            imgs = prepared.to('cuda', non_blocking=True)[None].float()
        else:
            from PIL import Image, ImageOps
            # Uniform patch-aligned resize, EXIF applied; exact dimensions recorded.
            rgb_list = []
            for path in paths:
                with Image.open(path) as image:
                    image = ImageOps.exif_transpose(image).convert('RGB')
                    w, h = image.size
                    size = (max(14, round(w / max(w, h) * resolution / 14) * 14), max(14, round(h / max(w, h) * resolution / 14) * 14))
                    rgb_list.append(np.asarray(image.resize(size, Image.Resampling.LANCZOS)))
            if len({array.shape for array in rgb_list}) != 1:
                raise ValueError('Pi3X profile requires equal post-resize aspect ratios; no silent cropping')
            prepared = torch.from_numpy(np.stack(rgb_list)).permute(0, 3, 1, 2).float().to('cuda')[None] / 255
        torch.cuda.synchronize()
        preprocess = time.perf_counter() - start
        start = time.perf_counter()
        with torch.inference_mode(), torch.autocast('cuda', dtype=dtype, enabled=precision != 'fp32' and family in {'da3', 'pi3x'}):
            if family == 'moge2':
                output = self.model.infer(prepared, resolution_level=2, apply_mask=True, force_projection=True, use_fp16=precision == 'fp16')
            elif family == 'mapanything':
                output = self.model.infer(prepared, memory_efficient_inference=True, minibatch_size=1, use_amp=precision != 'fp32', amp_dtype='bf16', apply_mask=True, mask_edges=False, apply_confidence_mask=False)
            elif family == 'da3':
                # Native network forward bypasses API's forced bf16 for honest fp32 selection.
                output = self.model.model(imgs, None, None, [], False, False, 'first')
            else:
                output = self.model(imgs=prepared)
        torch.cuda.synchronize()
        inference = time.perf_counter() - start
        start = time.perf_counter()
        cpu = lambda value: value.detach().float().cpu().numpy()
        views = []
        if family == 'moge2':
            depth, points = cpu(output['depth']), cpu(output['points'])
            k = cpu(output['intrinsics']); h, w = depth.shape
            k[0] *= w; k[1] *= h; k[0, 2] -= .5; k[1, 2] -= .5
            views.append(dict(rgb=rgb, depth=depth, points=points, mask=cpu(output['mask']).astype(bool), intrinsics=k, pose=np.eye(4)))
        elif family == 'mapanything':
            for item in output:
                views.append(dict(rgb=np.clip(cpu(item['img_no_norm'])[0] * 255, 0, 255).astype(np.uint8), depth=cpu(item['depth_z'])[0, ..., 0], points=cpu(item['pts3d_cam'])[0], mask=cpu(item['mask'])[0, ..., 0].astype(bool), confidence=cpu(item['conf'])[0].squeeze(), intrinsics=cpu(item['intrinsics'])[0], pose=cpu(item['camera_poses'])[0]))
        elif family == 'da3':
            # Official output conversion and RGB denormalization, no scale alignment.
            pred = self.da_output(output)
            image_array = prepared.permute(0, 2, 3, 1).cpu().numpy()
            pred.processed_images = (np.clip(image_array * np.array([.229, .224, .225]) + np.array([.485, .456, .406]), 0, 1) * 255).astype(np.uint8)
            for i, depth in enumerate(pred.depth):
                ext = np.eye(4); ext[:3] = pred.extrinsics[i][:3]
                points = unproject(depth, pred.intrinsics[i])
                views.append(dict(rgb=pred.processed_images[i], depth=depth, points=points, mask=np.isfinite(depth) & (depth > 0), confidence=pred.conf[i], intrinsics=pred.intrinsics[i], pose=np.linalg.inv(ext)))
        else:
            from pi3.utils.geometry import recover_intrinsic_from_rays_d
            rays = torch.nn.functional.normalize(output['local_points'], dim=-1)
            ks = cpu(recover_intrinsic_from_rays_d(rays, force_center_principal_point=True))[0]
            for i, points in enumerate(cpu(output['local_points'])[0]):
                views.append(dict(rgb=rgb_list[i], depth=points[..., 2], points=points, mask=np.isfinite(points).all(-1) & (points[..., 2] > 0), confidence=cpu(torch.sigmoid(output['conf']))[0, i, ..., 0], intrinsics=ks[i], pose=cpu(output['camera_poses'])[0, i]))
        return views, {'preprocessing': preprocess, 'inference': inference, 'output_transfer': time.perf_counter() - start}

    def close(self):
        if self.loop:
            self.loop.remove()
            self.loop = None
        self.model = None
        self.owner = None
        gc.collect()
        self.torch.cuda.empty_cache()
        self.torch.cuda.synchronize()
        return {'allocated_after_unload': self.torch.cuda.memory_allocated(), 'reserved_after_unload': self.torch.cuda.memory_reserved()}
