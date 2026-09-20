"""One durable two-GPU allocation; stage barriers and decisions live on-cluster."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from .protocol import PACKAGES,LIMIT,assignments
from .identity import verify,package
from . import gates


def stage(root,index,gpus,python,probe,worker_module='lab.probe_allocation.worker'):
    def execute(lane,gpu):
        environment = dict(os.environ,CUDA_VISIBLE_DEVICES=gpu)
        command = [str(python),'-m',worker_module,'--root',str(root),
                   '--index',str(index),'--lane',lane]+(['--probe'] if probe else [])
        case = json.loads((root/'assignments'/f'{index}.json').read_text())[lane]
        directory = root/'blocks'/str(index)/lane
        directory.mkdir(parents=True,exist_ok=True)
        with (directory/('probe.log' if probe else 'worker.log')).open('xb') as stream:
            subprocess.run(command,env=environment,stdout=stream,stderr=subprocess.STDOUT,
                           check=True,timeout=900 if probe else case['stop_seconds']+600)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(execute,lane,gpu) for lane,gpu in zip(('a','b'),gpus,strict=True)]
        for future in futures:
            future.result()


def read_rows(root,index,source):
    result = {}
    for lane in ('a','b'):
        directory = root/'blocks'/str(index)/lane
        row = json.loads((directory/'validated.json').read_text())
        if row['source']!=source or hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()!=row['result_sha256']:
            raise ValueError('stage result hash differs')
        result[lane] = row
    return result


def mechanism(rows):
    for lane in ('a','b'):
        reference = rows[0][lane]['refinement']['seconds']
        for index in (1,2):
            details = rows[index][lane]['refinement']
            if (details['seconds']>reference*1.10 or details['evaluated_points']!=1536
                    or details['rung']['age']!=12 or len(set(details['selected']))!=32):
                return False
    return True


def run(root):
    source = verify(root)
    identity = json.loads((root/'science/identity.json').read_text())
    if identity['job_id']!=os.environ.get('SLURM_JOB_ID') or identity['source_sha256']!=source:
        raise ValueError('coordinator job identity differs')
    gpus = os.environ.get('CUDA_VISIBLE_DEVICES','').split(',')
    if len(gpus)!=2 or len(set(gpus))!=2 or not all(gpus):
        raise ValueError('need exactly two distinct allocated GPUs')
    started = time.monotonic()
    frozen(root/'started.json',dict(source=source,job_id=identity['job_id'],
        utc=datetime.now(timezone.utc).isoformat(),limit_seconds=LIMIT,gpus=gpus))
    package(root)
    subprocess.run([sys.executable,'-m','venv',str(root/'venv')],check=True,timeout=60)
    python = root/'venv/bin/python'
    subprocess.run([str(python),'-m','pip','install','--disable-pip-version-check',
        '--no-input','--only-binary=:all:',*PACKAGES],check=True,timeout=900)
    frozen(root/'coordinator-process-gate.json',require_gpu_free_processes((os.getpid(),)))
    rows,branch,calibrated = {},'candidate',True
    stopped = None
    for index in range(15):
        if index==3 and branch=='reference':
            continue
        if index in (4,5) and branch=='reference':
            continue
        cases = assignments(index,branch)
        remaining = LIMIT-(time.monotonic()-started)
        if remaining < max(case['stop_seconds'] for case in cases.values())+1500:
            stopped = 'insufficient complete-block wall time'
            break
        frozen(root/'assignments'/f'{index}.json',cases)
        stage(root,index,gpus,python,True)
        if index==0:
            if not (root/'freshness.json').is_file():
                raise ValueError('freshness gate missing before any scoring')
        frozen(root/'blocks'/str(index)/'coordinator-gpu-gate.json',require_gpu_free_processes((os.getpid(),)))
        stage(root,index,gpus,python,False)
        rows[index] = read_rows(root,index,source)
        decision = dict(source=source,index=index,branch=branch,continue_campaign=True)
        if index==2 and not mechanism(rows):
            branch = 'reference'
            decision['reason'] = 'mechanism or overhead gate failed'
        if index==5 and not gates.short(rows):
            branch = 'reference'
            decision['reason'] = 'short selection gate failed'
        if index==7:
            spread = gates.difference(rows[6]['b']['loss'],rows[7]['a']['loss'])
            calibrated = spread is not None and abs(spread)<=.05
            decision.update(reference_repeat_delta=spread,calibrated=calibrated)
        if index==11 and not gates.development(rows,branch):
            if branch=='reference':
                stopped = 'reference development gate failed; release unused capacity'
            else:
                branch = 'reference'
            decision['reason'] = 'fresh development gate failed'
        decision.update(next_branch=branch,continue_campaign=stopped is None)
        frozen(root/'decisions'/f'{index}.json',decision)
        if stopped:
            break
    promote = branch=='candidate' and calibrated and 14 in rows and gates.promotion(rows)
    frozen(root/'science/summary.json',dict(status='success',source=source,
        completed_blocks=sorted(rows),branch=branch,stopped=stopped,
        candidate_gate_passed=promote,promotion_authorized=False,
        elapsed_seconds=time.monotonic()-started,ended_at=datetime.now(timezone.utc).isoformat()))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    root = parser.parse_args().root
    try:
        run(root)
    except BaseException:
        frozen(root/'failure.json',dict(status='failed',error=traceback.format_exc(),
            utc=datetime.now(timezone.utc).isoformat()))
        raise
