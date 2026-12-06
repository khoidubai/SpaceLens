"""Local-only pretrained MoGe-2 adapter; never silently downloads weights."""
from pathlib import Path
import sys
import time

import numpy as np

from .contracts import Prediction


class ReconstructionOOM(RuntimeError):
    pass


def retry_on_oom(operation, levels, oom_type, cleanup):
    """Retry only recognized OOMs with documented lower token budgets."""
    attempts = []
    for level in dict.fromkeys(levels):
        try:
            return operation(level), attempts + [{"resolution_level": level, "status": "ok"}]
        except oom_type:
            attempts.append({"resolution_level": level, "status": "out_of_memory"})
            cleanup()
    raise ReconstructionOOM(f"GPU OOM at all attempted resolution levels: {attempts}")


class MoGe2Adapter:
    def __init__(self, checkpoint, source, device="cuda", expected_revision=None):
        checkpoint, source = Path(checkpoint), Path(source)
        if not checkpoint.is_file():
            raise FileNotFoundError("Local MoGe-2 checkpoint missing; run prepare_moge2.py")
        if not (source / "moge/model/v2.py").is_file():
            raise FileNotFoundError("Pinned official MoGe-2 source checkout missing")
        if expected_revision:
            # Validate Git HEAD without depending on Git trust configuration.
            head = (source / ".git/HEAD").read_text(encoding="ascii").strip()
            if head != expected_revision:
                raise ValueError("MoGe source must be detached at the configured revision")
        sys.path.insert(0, str(source.resolve()))
        import torch
        from moge.model.v2 import MoGeModel

        self.torch, self.device = torch, torch.device(device)
        if self.device.type == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable; verify the installed GPU wheel/driver")
        self.checkpoint = checkpoint
        self.load_seconds = 0.0
        start = time.perf_counter()
        try:
            state = torch.load(checkpoint, map_location="cpu", weights_only=True)
            self.model = MoGeModel(**state["model_config"])
            # Fail on a mismatched checkpoint instead of keeping random heads.
            self.model.load_state_dict(state["model"], strict=True)
            del state
            if not hasattr(self.model, "scale_head"):
                raise ValueError("Checkpoint lacks a metric-scale head")
            self.model = self.model.eval().to(self.device)
            self.synchronize()
        except torch.cuda.OutOfMemoryError as error:
            torch.cuda.empty_cache()
            raise ReconstructionOOM("OOM loading weights; select the official ViT-S checkpoint") from error
        self.load_seconds = time.perf_counter() - start

    def synchronize(self):
        if self.device.type == "cuda":
            self.torch.cuda.synchronize(self.device)

    def predict(self, image_rgb, resolution_level=2):
        torch = self.torch
        image = torch.from_numpy(np.ascontiguousarray(image_rgb)).permute(2, 0, 1)
        image = image.to(device=self.device, dtype=torch.float32) / 255.0

        def infer(level):
            with torch.inference_mode():
                output = self.model.infer(image, resolution_level=level, apply_mask=True,
                                          force_projection=True, use_fp16=self.device.type == "cuda")
            self.synchronize()
            return {key: value.detach().float().cpu().numpy()
                    for key, value in output.items() if value is not None}

        output, attempts = retry_on_oom(
            infer, [resolution_level, 0], torch.cuda.OutOfMemoryError, torch.cuda.empty_cache)
        prediction = Prediction(points=output["points"], depth=output["depth"],
                                mask=output["mask"].astype(bool), intrinsics=output["intrinsics"],
                                normals=output.get("normal"),
                                metadata={"adapter": "moge2", "attempts": attempts,
                                          "num_tokens_range": self.model.num_tokens_range,
                                          "effective_num_tokens": int(self.model.num_tokens_range[0] + attempts[-1]["resolution_level"] / 9 * (self.model.num_tokens_range[1] - self.model.num_tokens_range[0])),
                                          "force_projection": True, "precision": "mixed_fp16" if self.device.type == "cuda" else "fp32"})
        prediction.validate()
        return prediction
