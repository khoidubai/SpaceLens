"""Local single-image jobs; real pretrained inference stays in the isolated worker."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import subprocess
import threading
import uuid
from typing import Literal

from fastapi import HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from .storage import ID, read_json, now
from services.api.lab.common import write as write_json


class SegmentRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    input_id: str
    threshold: float = Field(default=.25, ge=.1, le=.8, allow_inf_nan=False)
    categories: str = Field(default='', max_length=600)


class RemoveRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    segmentation_id: str
    selected_ids: list[StrictInt] = Field(min_length=1, max_length=64)
    grow: int = Field(default=5, ge=0, le=20, strict=True)
    model: Literal['sd-controlnet','lama','powerpaint','objectclear','sdxl','flux-fill'] = 'sd-controlnet'
    background_prompt: str = Field(default='', max_length=400)


class SuggestRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    segmentation_id: str
    selected_ids: list[StrictInt] = Field(min_length=1,max_length=64)
    model: Literal['smolvlm','qwen2b','qwen4b'] = 'smolvlm'


def model_registry(root, background=False):
    source = Path(__file__).resolve().parents[3]
    registry = read_json(source / ('configs/background_models.json' if background else 'configs/removal_models.json'))['models']
    records=[]
    for item in registry:
        executable = 'Scripts/python.exe' if os.name == 'nt' else 'bin/python'
        available = item['enabled'] and (root / item['environment'] / executable).is_file() and (root / item['manifest']).is_file()
        available = available and all((root/item[key]).is_file() for key in ('runtime','vendor') if key in item)
        available = available and item.get('platform',os.name)==os.name
        records.append({'id':item['id'],'name':item['name'],'available':bool(available),
            'supports_prompt':item.get('supports_prompt',False),
            'note': item.get('note','Ready') if available else item.get('note','Not enabled or local runtime/weights unavailable')})
    return records


class ObjectJobs:
    def __init__(self, store, gpu_lock):
        self.store, self.gpu_lock = store, gpu_lock
        self.directory = store.root / 'artifacts/phase1c'
        self.directory.mkdir(parents=True, exist_ok=True)
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='spacelens-1c')
        self.lock = threading.Lock()
        self.active = False

    def path(self, identity):
        if not ID.fullmatch(identity):
            raise ValueError('Invalid1C ID')
        return self.directory / identity

    def get(self, identity):
        return read_json(self.path(identity) / 'job.json')

    def recover(self):
        for path in self.directory.glob('*/job.json'):
            value = read_json(path)
            if value['status'] in {'queued', 'running'}:
                value.update(status='failed', stage='Interrupted by server restart')
                write_json(path, value)

    def submit(self, operation, request):
        model = request.get('model','sd-controlnet' if operation=='remove' else 'smolvlm')
        if operation=='remove':
            entry=next((m for m in model_registry(self.store.root) if m['id']==model),None)
            if not entry:raise HTTPException(422,'Unknown removal model')
            if request.get('background_prompt','').strip() and not entry['supports_prompt']:
                raise HTTPException(422,'This model does not accept background text')
            if not entry['available']:raise HTTPException(503,entry['note'])
        if operation=='suggest':
            entry=next((m for m in model_registry(self.store.root,True) if m['id']==model),None)
            if not entry or not entry['available']:raise HTTPException(503,'Selected local VLM/runtime unavailable')
        environment = {'lama':'.venv-lama','powerpaint':'.venv-powerpaint'}.get(model,'.venv-defurnish')
        interpreter = self.store.root / environment / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
        if not interpreter.is_file():
            raise HTTPException(503, 'Isolated defurnishing environment is missing')
        try:
            if operation == 'segment':
                self.store.input(request['input_id'])
            else:
                source = self.get(request['segmentation_id'])
                objects = read_json(self.path(source['id']) / 'objects.json')
                chosen = request['selected_ids']
                if source['operation'] != 'segment' or source['status'] != 'completed':
                    raise ValueError('Completed segmentation required')
                if len(set(chosen)) != len(chosen) or not set(chosen) <= {o['id'] for o in objects}:
                    raise ValueError('Invalid object selection')
        except (ValueError, OSError, KeyError):
            raise HTTPException(422, 'Input/segmentation/selection is unavailable or invalid')
        with self.lock:
            if self.active or not self.gpu_lock.acquire(blocking=False):
                raise HTTPException(409, 'GPU is busy; wait for the current job')
            try:
                identity = uuid.uuid4().hex
                folder = self.path(identity); folder.mkdir()
                job = dict(id=identity, operation=operation, request=request, status='queued', stage='Queued', created_utc=now())
                write_json(folder / 'job.json', job)
                self.active = True
                self.pool.submit(self.execute, identity, interpreter)
                return job
            except Exception:
                self.active = False; self.gpu_lock.release(); raise

    def execute(self, identity, interpreter):
        folder = self.path(identity)
        source = Path(__file__).resolve().parents[3]
        try:
            with (folder / 'worker.log').open('w', encoding='utf-8') as log:
                result = subprocess.run([str(interpreter), '-m', 'services.api.visual_demo.object_worker',
                    '--data-root', str(self.store.root), '--job-id', identity], cwd=source,
                    env={**os.environ, 'HF_HUB_OFFLINE':'1', 'TRANSFORMERS_OFFLINE':'1', 'PYTHONUTF8':'1'},
                    stdout=log, stderr=subprocess.STDOUT, timeout=600)
            if result.returncode:
                raise RuntimeError('Inference worker failed; see local worker.log')
        except Exception as error:
            job = self.get(identity)
            job.update(status='failed', stage='Failed', error=str(error))
            write_json(folder / 'job.json', job)
        finally:
            with self.lock:
                self.active = False; self.gpu_lock.release()


def register(app, store, runner, static):
    jobs = ObjectJobs(store, runner.gpu_lock)
    app.state.object_jobs = jobs

    @app.get('/phase1c')
    def page():
        return FileResponse(static / 'phase1c/index.html')

    @app.get('/api/phase1c/models')
    def models():
        return model_registry(store.root)

    @app.get('/api/phase1c/vlm-models')
    def background_models():
        return model_registry(store.root,True)

    @app.post('/api/phase1c/segment', status_code=202)
    def segment(body: SegmentRequest):
        return jobs.submit('segment', body.model_dump())

    @app.post('/api/phase1c/remove', status_code=202)
    def remove(body: RemoveRequest):
        return jobs.submit('remove', body.model_dump())

    @app.post('/api/phase1c/suggest',status_code=202)
    def suggest(body: SuggestRequest):
        return jobs.submit('suggest',body.model_dump())

    @app.get('/api/phase1c/jobs/{identity}')
    def job(identity: str):
        try:
            value = jobs.get(identity)
            if value['status'] == 'completed' and value['operation'] == 'segment':
                value['objects'] = read_json(jobs.path(identity) / 'objects.json')
            if (jobs.path(identity) / 'metrics.json').is_file():
                value['metrics'] = read_json(jobs.path(identity) / 'metrics.json')
            return value
        except (ValueError, OSError):
            raise HTTPException(404, '1C job not found')

    @app.get('/api/phase1c/jobs/{identity}/files/{name}')
    def artifact(identity: str, name: str):
        if name not in {'input.png','result.png','raw-model.png','removal-mask.png','objects.json','metrics.json'} and not re.fullmatch(r'mask-\d{3}\.png',name):
            raise HTTPException(404, 'Unknown artifact')
        try:
            path = jobs.path(identity) / name
            if not path.is_file():
                raise FileNotFoundError()
            return FileResponse(path)
        except (ValueError, OSError):
            raise HTTPException(404, 'Artifact unavailable')
    return jobs
