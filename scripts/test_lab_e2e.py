"""Run real registered GPU models through the durable laboratory and verify exports."""
import argparse
import io
import json
from pathlib import Path
import time
import urllib.request
import zipfile
from xml.etree import ElementTree


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', default='http://127.0.0.1:8765')
    p.add_argument('--models', nargs='+', default=['moge2','mapanything','da3-small','da3-base','da3-large','pi3x'])
    p.add_argument('--repeats', type=int, default=3); p.add_argument('--warmups', type=int, default=1)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--experiment', help='Verify/reopen an already executed experiment without rerunning models')
    args = p.parse_args()
    if args.report.exists(): raise FileExistsError('Use a fresh E2E report path')
    def raw(path, body=None):
        req = urllib.request.Request(args.url + path, data=json.dumps(body).encode() if body is not None else None, headers={'Content-Type':'application/json','Origin':args.url})
        with urllib.request.urlopen(req, timeout=60) as response: return response.read()
    def request(path, body=None): return json.loads(raw(path, body))
    models = {m['id']:m for m in request('/api/lab/models')['models']}
    dataset = next(d for d in request('/api/lab/datasets') if d['id']=='official-indoor')
    scene = next(s for s in dataset['scenes'] if s['id']=='official-desk')
    copied = request('/api/lab/datasets', {'name':'Official Desk laboratory E2E', 'scenes':[scene]})
    configurations = [{'model_id':key,'resolution':280,'precision':models[key]['precisions'][0],'confidence':0 if key=='moge2' else .2,
                       'geometry':{'statistical_neighbors':20,'statistical_std':2,'voxel':.03,'target_faces':20000,'tsdf':True,'normals':True}} for key in args.models]
    body = {'name':'Six-model real indoor benchmark','description':'Actual official Desk photos; per-image MoGe, joint multi-view for supported models. No ground-truth accuracy.',
            'dataset_id':copied['id'],'scene_ids':[scene['id']],'subsets':[1,2],'configurations':configurations,
            'repeats':args.repeats,'warmups':args.warmups,'seed':42,'retention':'all','output_directory':'artifacts/benchmarks/laboratory-e2e'}
    experiment = request('/api/lab/experiments/'+args.experiment) if args.experiment else request('/api/lab/experiments', body)
    print('EXPERIMENT',experiment['id'],flush=True)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps({'status':'running','experiment_id':experiment['id'],'configuration':body},indent=2)+'\n',encoding='utf-8')
    started=time.monotonic();last=None
    while True:
        result=request('/api/lab/experiments/'+experiment['id']); progress=(result['status'],result.get('completed_units'),result.get('current_model'))
        if progress!=last: print(progress,'rows',len(result['rows']),flush=True);last=progress
        if result['status'] not in {'queued','running','cancelling'}:break
        if time.monotonic()-started>2400:raise TimeoutError('E2E worker timeout; intermediate records retained')
        time.sleep(1)
    root='/api/lab/experiments/'+experiment['id']+'/files/'
    summary=json.loads(raw(root+'summary.json'));assert len(summary['rows'])==len(result['rows'])
    assert len(summary['statistics'])>0
    for filename in ['summary.csv','summary.xlsx','report.md','hardware.json','dataset_manifest.json']:
        data=raw(root+filename);assert len(data)>0
        if filename.endswith('.xlsx'):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                assert archive.testzip() is None
                tree=ElementTree.fromstring(archive.read('xl/worksheets/sheet1.xml'))
                assert len(tree.findall('.//{*}row'))==len(result['rows'])+1
    verified=0
    for row in result['rows']:
        if row['status']!='completed' or row.get('warmup'):continue
        path=root+row['unit_id']+'/'+row['run_id']+'/'
        for filename,magic in [('raw.glb',b'glTF'),('refined.glb',b'glTF'),('tsdf.glb',b'glTF'),('raw.ply',b'ply'),('depth-00.png',b'\x89PNG')]:
            assert raw(path+filename).startswith(magic),filename
        assert row['accuracy'] is None
        assert row['gpu_peak_allocated_bytes']>0 and row['inference_seconds']>0
        verified+=1
    for field in ['inference_seconds','total_seconds','gpu_peak_allocated_bytes','output_bytes']:
        assert ElementTree.fromstring(raw(root+'charts/'+field+'.svg')).tag.endswith('svg')
    export=raw(root+'experiment.zip')
    with zipfile.ZipFile(io.BytesIO(export)) as archive:assert archive.testzip() is None
    report={'status':'pass' if result['status']=='completed' else 'completed_with_failures','experiment_id':experiment['id'],'configuration':body,
            'measured_rows':len(result['rows']),'verified_3d_outputs':verified,'export_zip_bytes':len(export),'experiment':result,'summary':summary}
    args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('E2E',report['status'],'verified outputs',verified,flush=True)
    if report['status']!='pass':raise SystemExit(1)


if __name__=='__main__':main()
