"""Validate frozen PHASE1B-004 real artifacts and write portable small evidence."""
import argparse
import hashlib
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
RUNS = ('desk-forward-003', 'desk-reverse-001', 'official-room4-001', 'official-room8-001')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def validate(root, evidence):
    import numpy as np
    from PIL import Image, ImageDraw
    import trimesh
    pilots = root / 'artifacts/phase1b/mvinpainter-pilots'
    report = {'task': 'PHASE1B-004', 'ground_truth_available': False,
              'accuracy': None, 'runs': {}, 'failures': {}, 'checks': [], 'source_files': []}
    for name in RUNS:
        folder = pilots / name
        metrics = json.loads((folder / 'metrics.json').read_text())
        assert metrics['status'] == 'completed_appearance_pilot', name
        count = metrics['profile']['frame_count']
        assert len(set(item['image'] for item in metrics['input_hashes'])) == count
        assert metrics['strict_checkpoint_loading'] == '<All keys matched successfully>'
        assert not any(metrics['safety_flags'])
        flow = np.load(folder / 'flows.npy', allow_pickle=False)
        assert flow.shape == (1, 3, count - 1, 256, 256) and np.isfinite(flow).all()
        for i, (source, mask) in enumerate(zip(metrics['source_inputs'], metrics['masks'])):
            assert digest(root / source) == metrics['input_hashes'][i]['image']
            assert digest(root / mask) == metrics['input_hashes'][i]['mask']
            image = np.array(Image.open(root / source).convert('RGB'))
            output = np.array(Image.open(folder / f'output-{i:02d}.png').convert('RGB'))
            assert image.shape == output.shape
            if i:
                support = np.array(Image.open(root / mask).convert('L')) == 0
                assert np.array_equal(image[support], output[support]), (name, i)
        if metrics['case'] == 'official-room':
            sheet = Image.new('RGB', (1024, ((count + 1) // 2) * 288), '#182332')
            draw = ImageDraw.Draw(sheet)
            for i in range(count):
                x, y = (i % 2) * 512, (i // 2) * 288
                original = Image.open(root / metrics['source_inputs'][i]).convert('RGB')
                result = Image.open(folder / f'output-{i:02d}.png').convert('RGB')
                sheet.paste(original, (x, y + 32)); sheet.paste(result, (x + 256, y + 32))
                draw.text((x + 5, y + 8), f'View{i}: actual input', fill='white')
                label = 'Fixed edited reference' if i == 0 else 'MVInpainter result'
                draw.text((x + 261, y + 8), label, fill='white')
            sheet.save(folder / 'contact-sheet.png')
        else:
            comparison = json.loads((folder / 'comparison.json').read_text())
            mesh = trimesh.load(folder / 'empty.glb', force='scene')
            assert mesh.geometry and all(np.isfinite(g.vertices).all() for g in mesh.geometry.values())
            assert sum(len(g.faces) for g in mesh.geometry.values()) == comparison['geometry']['triangles']
            metrics['comparison'] = comparison
            baseline = pilots / ('desk-sd256-reverse-001' if metrics['reverse'] else 'desk-sd256-forward-001')
            baseline_metrics = json.loads((baseline / 'metrics.json').read_text())
            assert baseline_metrics['reference_sha256'] == metrics['reference_sha256']
            assert baseline_metrics['input_hashes'] == metrics['input_hashes']
            assert baseline_metrics['status'] == 'completed_matched_baseline'
            metrics['matched_baseline'] = baseline_metrics
        metrics['artifact_manifest'] = [
            {'path': str(p.relative_to(root)).replace('\\', '/'), 'bytes': p.stat().st_size, 'sha256': digest(p)}
            for p in sorted(folder.iterdir()) if p.is_file()]
        report['runs'][name] = metrics
        report['checks'].append({'run': name, 'status': 'PASS',
            'checks': ['distinct unchanged real inputs', 'strict pretrained state', 'finite real flow',
                       'correct image coordinates', 'unchanged unmasked target pixels', 'safety flags clear']
                      + (['matched reference/inputs', 'real finite GLB geometry and triangle count']
                         if metrics['case'] == 'desk' else ['actual input/output contact sheet'])})
    for name in ('desk-forward-001', 'desk-forward-002'):
        report['failures'][name] = json.loads((pilots / name / 'metrics.json').read_text())
        assert report['failures'][name]['status'] == 'failed'
    report['weights_manifest'] = json.loads((root / 'models/mvinpainter/verified-files.json').read_text())
    paths = [*SOURCE.glob('configs/mvinpainter*.json'),
             *SOURCE.glob('ml/defurnishing/*mvinpainter*.py'), SOURCE / 'ml/defurnishing/mmflow_compat.py',
             *SOURCE.glob('scripts/*mvinpainter*.py'),
             SOURCE / 'environments/windows/mvinpainter/requirements.lock']
    report['source_files'] = [{'path': str(p.relative_to(SOURCE)).replace('\\', '/'), 'sha256': digest(p)}
                              for p in sorted(paths)]
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    for name, metrics in report['runs'].items():
        stage = metrics['stages'][-1]
        print(name, 'infer_s=', round(stage['inference_seconds'], 3),
              'total_s=', round(metrics['total_worker_seconds'], 3),
              'allocated_GiB=', round(stage['gpu_peak_allocated_bytes'] / 1024 ** 3, 4),
              'reserved_GiB=', round(stage['gpu_peak_reserved_bytes'] / 1024 ** 3, 4),
              'board_GiB=', round(metrics['sampled_board_peak_used_bytes'] / 1024 ** 3, 4))
    print('PASS:4 actual runs,2 matched comparisons,2 preserved failures; no ground-truth accuracy')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root', type=Path, required=True)
    p.add_argument('--evidence', type=Path, default=SOURCE / 'research/experiments/phase1b-004/validation.json')
    a = p.parse_args(); validate(a.data_root, a.evidence)
