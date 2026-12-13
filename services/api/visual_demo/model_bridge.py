"""Expose real laboratory reconstructions through the main demo's viewer contract."""
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict
from typing import Literal
from services.api.lab.common import read
from services.api.lab.registry import model_by_id, status


class ModelScan(BaseModel):
    model_config = ConfigDict(extra='forbid')
    model_id: str
    input_ids: list[str]
    mode: Literal['quick', 'multi']
    same_scene: bool = False
    case_id: str | None = None
    assume_upright: bool = False


def mount(app, root, store, lab, legacy_runs, legacy_result):
    @app.post('/api/demo/jobs', status_code=202)
    def generate(body: ModelScan):
        try:
            count = len(body.input_ids)
            if len(set(body.input_ids)) != count or (body.mode == 'quick' and count != 1) or (body.mode == 'multi' and not 2 <= count <= 4):
                raise ValueError('Quick Scan requires one image; Multi-View requires 2–4 distinct images')
            if body.mode == 'multi' and not body.same_scene: raise ValueError('Confirm all images belong to the same room')
            spec = model_by_id(root, body.model_id)
            if body.mode == 'multi' and 'multi' not in spec['input_modes']: raise ValueError('Selected model does not support multi-view')
            if not status(root, spec)['runtime_available']: raise ValueError('Model runtime/checkpoint unavailable')
            if body.assume_upright: raise ValueError('Upright assumption is only available in the original baseline profiles')
            images = [store.input(key) for key in body.input_ids]
            if body.case_id:
                case = next((c for c in store.cases() if c['id'] == body.case_id), None)
                if not case or any(key not in case['input_ids'] for key in body.input_ids): raise ValueError('Inputs do not belong to the selected case')
            dataset = lab.datasets.save({'name': 'Main demo input', 'scenes': [{'id': 'room', 'name': 'Selected room',
                'same_scene_assertion': body.same_scene, 'images': [{'path': str(i['path']), 'name': i['name'], 'id': key} for i, key in zip(images, body.input_ids)]}]})
            record = lab.create({'name': 'Main demo ' + spec['name'], 'dataset_id': dataset['id'], 'scene_ids': ['room'], 'subsets': [count],
                'configurations': [{'model_id': spec['id'], 'resolution': 280, 'precision': spec['precisions'][0], 'confidence': 0,
                                    'geometry': {'target_faces': 20000}}], 'repeats': 1, 'warmups': 0, 'retention': 'all',
                'demo_context': {'input_ids': body.input_ids, 'case_id': body.case_id, 'mode': body.mode, 'same_scene': body.same_scene}})
            return {**record, 'kind': 'experiment', 'stage': 'Queued'}
        except (ValueError, KeyError, OSError) as error: raise HTTPException(422, str(error))

    @app.get('/api/demo/runs')
    def runs():
        result = legacy_runs()
        for exp in lab.history():
            if exp['status'] == 'completed' and exp['configuration'].get('demo_context'):
                config = exp['configuration']; context = config['demo_context']
                result.append({'id': exp['id'], 'kind': 'laboratory', 'name': exp['name'], 'mode': context['mode'],
                               'model_id': config['configurations'][0]['model_id'], 'created_utc': exp['created_utc']})
        return sorted(result, key=lambda run: run.get('created_utc', ''), reverse=True)

    @app.get('/api/demo/runs/{key}')
    def result(key: str):
        if not key.startswith('EXP-'): return legacy_result(key)
        try:
            exp = lab.get(key)
            context = exp['configuration']['demo_context']
            row = next(r for r in lab.rows(key) if r['status'] == 'completed' and not r.get('warmup'))
            directory = lab.location(key) / row['unit_id'] / row['run_id']; geo = row['geometry']; files = geo['files']
            prefix = f"/api/lab/experiments/{key}/files/{row['unit_id']}/{row['run_id']}/"
            geometry = lambda kind: {'valid_points': geo['raw_point_count'] if kind == 'raw' else geo['refined_point_count'],
                'mesh_vertices': geo[kind]['vertices'], 'mesh_triangles': geo[kind]['triangles'], 'glb_bytes': files[kind + '.glb'],
                'pointcloud_bytes': files[kind + '.ply']}
            views = [{'input_id': image, 'name': store.input(image)['name'], 'rgb': f'/api/inputs/{image}/image',
                      'depth': prefix + f'depth-{i:02d}.png'} for i, image in enumerate(context['input_ids'])]
            return {'id': key, 'kind': 'laboratory', 'name': exp['name'], 'model_id': row['model_id'], 'scale': row['scale'],
                'mode': context['mode'], 'case_id': context.get('case_id'), 'same_scene': context.get('same_scene', context['mode'] == 'multi'), 'views': views,
                'metrics': {'timings_seconds': {'inference': row['inference_seconds']}, 'gpu_peak_allocated_bytes': row['gpu_peak_allocated_bytes'], 'geometry': geometry('raw')},
                'simplified_geometry': geometry('refined'), 'total_processing_seconds': row['total_seconds'],
                'total_processing_scope': 'Measured model load/verification + inference worker + geometry; excludes queue/import/ZIP',
                'room': read(directory / 'room.json'), 'files': {'rgb': views[0]['rgb'], 'depth_preview': prefix + 'depth-00.png',
                 'full_mesh': prefix + 'raw.glb', 'simplified_mesh': prefix + 'refined.glb', 'pointcloud': prefix + 'raw.ply',
                 'room': prefix + 'room.json', 'camera_poses': prefix + 'camera_poses.json', 'metrics': prefix + 'inference.json',
                 'numeric_maps': prefix + 'view-00.npz', 'export': f'/api/lab/experiments/{key}/files/experiment.zip'}}
        except (ValueError, KeyError, OSError, StopIteration) as error: raise HTTPException(404, 'Completed demo reconstruction unavailable')

    return {'result': result, 'runs': runs}
