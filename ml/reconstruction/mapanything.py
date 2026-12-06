"""Isolated official MapAnything adapter with explicit poses and OOM attempts."""
from pathlib import Path
import json
import sys
import time
import subprocess
from unittest.mock import patch

import numpy as np


class MapAnythingAdapter:
    def __init__(self, root, config):
        self.root, self.config = Path(root), config
        source = self.root / ".cache/vendor/map-anything"
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
        if revision != config["source_revision"]:
            raise ValueError("MapAnything source revision differs from pinned config")
        weights = self.root / config["checkpoint_local"]
        if not (weights / "model.safetensors").is_file():
            raise FileNotFoundError("Local MapAnything weights missing; run prepare_mapanything.py")
        sys.path.insert(0, str(source))
        import torch
        from safetensors.torch import load_model
        from mapanything.models import MapAnything
        self.torch = torch
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA required for the measured MapAnything profile")
        start = time.perf_counter()
        model_config = json.loads((weights / "config.json").read_text())
        # UniCeption still calls torch.hub for code when pretrained=False. Route
        # that exact constructor to pinned official local code, never new weights.
        model_config["encoder_config"]["torch_hub_pretrained"] = False
        encoder_source = self.root / ".cache/vendor/dinov2"
        encoder_revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=encoder_source, text=True).strip()
        if encoder_revision != config["encoder_source_revision"]:
            raise ValueError("DINOv2 constructor source differs from pinned revision")
        original_load = torch.hub.load

        def local_encoder(repo, name, *args, **kwargs):
            if repo != "facebookresearch/dinov2" or name != "dinov2_vitl14" or kwargs.get("pretrained") is not False:
                raise ValueError("Unexpected network/model request during local MapAnything initialization")
            return original_load(str(encoder_source), name, *args, source="local", **kwargs)

        with patch.object(torch.hub, "load", local_encoder):
            self.model = MapAnything(**model_config)
        # Same loader as official HF mixin: restores shared parameter aliases
        # omitted by safetensors serialization while strictly checking all tensors.
        load_model(self.model, str(weights / "model.safetensors"), strict=True)
        self.model = self.model.eval().to("cuda")
        torch.cuda.synchronize()
        self.load_seconds = time.perf_counter() - start

    def predict(self, images, long_edge=None):
        from mapanything.utils.image import load_images
        torch = self.torch
        long_edge = long_edge or self.config["resize_long_edge"]
        attempts = []
        preprocessing_seconds = 0.0
        for size in dict.fromkeys([long_edge, self.config["fallback_long_edge"]]):
            if size not in {280, 518}:
                raise ValueError("Measured MapAnything profile supports long edge 280 or 518")
            preprocess_start = time.perf_counter()
            views = load_images([str(path) for path in images], resize_mode="longest_side", size=size)
            preprocessing_seconds += time.perf_counter() - preprocess_start
            start = time.perf_counter()
            try:
                with torch.inference_mode():
                    outputs = self.model.infer(views, memory_efficient_inference=True, minibatch_size=1,
                                               use_amp=True, amp_dtype="bf16", apply_mask=True,
                                               mask_edges=True, apply_confidence_mask=False)
                torch.cuda.synchronize()
                results = [{key: value.detach().float().cpu().numpy()[0]
                            for key, value in pred.items() if isinstance(value, torch.Tensor)} for pred in outputs]
                attempts.append({"long_edge": size, "views": len(images), "status": "ok"})
                return results, {"inference_seconds": time.perf_counter() - start, "preprocessing_seconds": preprocessing_seconds,
                                 "attempts": attempts}
            except torch.cuda.OutOfMemoryError:
                attempts.append({"long_edge": size, "views": len(images), "status": "out_of_memory"})
                del views
                torch.cuda.empty_cache()
        raise RuntimeError("MapAnything GPU OOM after supported low-resolution retry: " + str(attempts))
