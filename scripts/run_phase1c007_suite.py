"""Resume the explicitly declared sequential primary pilot as weights become ready."""
import argparse
import json
from pathlib import Path
import subprocess
import time

SOURCE=Path(__file__).resolve().parents[1]

def run(root):
    directory=root/'artifacts/phase1c007';logs=directory/'logs';logs.mkdir(parents=True,exist_ok=True)
    python=root/'.venv-defurnish/Scripts/python.exe'
    trials=[('qwen4b','all'),('qwen2b','all'),('sdxl','tv'),('sdxl','all'),('objectclear','tv'),('objectclear','all')]
    records=[]
    for model,case in trials:
        name=f'{model}-{case}-512'+('-vulkan' if model=='qwen4b' else '')+'-001'
        folder=directory/name;metrics=folder/'metrics.json'
        if metrics.is_file():
            record=json.loads(metrics.read_text(encoding='utf-8'))
            records.append(dict(run=name,status=record['status'],resume='existing immutable attempt'))
            print('RESUMED',name,record['status'],flush=True);continue
        if case=='all' and model in {'sdxl','objectclear'}:
            first=directory/f'{model}-tv-512-001/metrics.json'
            if not first.is_file() or json.loads(first.read_text(encoding='utf-8'))['status']!='completed':
                records.append(dict(run=name,status='not_run',reason='TV primary failed;no redundant same-profile secondary attempt'))
                print('NOT RUN',name,'primary TV failed',flush=True);continue
        required=[root/'models'/('phase1c007-'+model)/'verified-files.json']
        if model=='qwen4b':required.append(root/'.cache/tools/llama-b13742-vulkan/verified-runtime.json')
        last=0
        while not all(p.is_file() for p in required):
            if time.monotonic()-last>60:
                print('WAITING',name,'verified weights/runtime',flush=True);last=time.monotonic()
            time.sleep(2)
        command=[str(python),str(SOURCE/'scripts/run_phase1c007.py'),'--data-root',str(root),'--output',str(folder),
            '--model',model,'--case',case,'--resolution','512','--steps','20']
        if model=='qwen4b':command+=['--native-backend','vulkan']
        print('RUNNING',name,flush=True)
        with (logs/(name+'.log')).open('w',encoding='utf-8') as log:
            process=subprocess.run(command,cwd=SOURCE,stdout=log,stderr=subprocess.STDOUT)
        record=json.loads(metrics.read_text(encoding='utf-8')) if metrics.is_file() else dict(status='startup_failed')
        records.append(dict(run=name,status=record['status'],exit_code=process.returncode))
        print('RESULT',name,record['status'],flush=True)
        (directory/'suite-progress.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    print('PILOT FINISHED',json.dumps(records),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-root',type=Path,required=True)
    run(p.parse_args().data_root.resolve())
