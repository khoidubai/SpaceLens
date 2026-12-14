"""Resolution/reference-matched real SD-ControlNet baseline, no forced texture warp."""
import argparse
import json
import os
from pathlib import Path
import sys
import time

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE))
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'


def execute(root, mv, output):
    import numpy as np
    from PIL import Image
    from services.api.lab.common import gpu_lease
    from ml.defurnishing.models import inpaint
    from ml.defurnishing.mvinpainter import restore
    from scripts.run_mvinpainter import case_inputs
    from scripts.run_defurnishing import write
    if output.exists() and any(output.iterdir()):
        raise FileExistsError('Fresh baseline output required')
    output.mkdir(parents=True, exist_ok=True)
    record = json.loads((mv / 'metrics.json').read_text())
    if record['status'] != 'completed_appearance_pilot' or record['case'] != 'desk':
        raise ValueError('Completed matched Desk pilot required')
    config = json.loads((SOURCE / 'configs/defurnishing.json').read_text())
    config['profile'].update(id='sd-controlnet-matched256-50step-referencefixed-v1', diffusion_long_edge=256, steps=50)
    images, masks, ref, order = case_inputs(root, 'desk', record['reverse'])
    previous = root / 'artifacts/phase1b/defurnish-pilots/desk-full-001/views'
    views = []
    for index, original_index in enumerate(order):
        image = Image.open(mv / ('reference.png' if index == 0 else f'input-{index:02d}.png')).convert('RGB')
        mask = np.array(Image.open(mv / f'mask-{index:02d}.png')) > 0
        if index == 0:
            mask[:] = False
        edges = Image.open(previous / f'{original_index:02d}/structure-edges.png').convert('L')
        from ml.defurnishing.mvinpainter import letterbox
        edges, _ = letterbox(edges, 256, True)
        views.append({'image': image, 'mask': mask, 'edges': np.array(edges)})
    metrics = {'status': 'running', 'stages': [], 'profile': config['profile'],
               'reference_sha256': record['reference_sha256'], 'input_hashes': record['input_hashes']}
    start = time.perf_counter()
    try:
        with gpu_lease(root):
            inpaint(root, config, views, metrics['stages'], lambda text: print(text, flush=True))
        for index, view in enumerate(views):
            padded = Image.fromarray(view['clean_rgb'])
            padded.save(output / f'generated-{index:02d}.png')
            full = np.array(restore(padded, record['input_transforms'][index]))
            original = np.array(Image.open(images[index]).convert('RGB'))
            mask = np.array(Image.open(masks[index])) > 0
            final = np.where(mask[..., None], full, original) if index else np.array(Image.open(ref).convert('RGB'))
            Image.fromarray(final).save(output / f'output-{index:02d}.png')
        metrics['status'] = 'completed_matched_baseline'
    finally:
        metrics['appearance_worker_seconds'] = time.perf_counter() - start
        metrics['scope'] = 'Baseline at256,50steps,one target; fixed reference,no cross-view reprojection; includes loading/hash validation,excludes imports'
        write(output / 'metrics.json', metrics)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root', required=True, type=Path)
    p.add_argument('--mv-run', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    execute(a.data_root, a.mv_run, a.output)
