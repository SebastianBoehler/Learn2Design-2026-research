"""Single-allocation finite campaign, independent of laptop and heartbeat."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.probe_allocation.coordinator import stage,read_rows
from lab.probe_allocation.identity import verify,package
from .protocol import PACKAGES,LIMIT,BLOCKS,assignments
from . import gates


def run(root):
    source = verify(root)
    identity = json.loads((root/'science/identity.json').read_text())
    if identity['job_id']!=os.environ.get('SLURM_JOB_ID') or identity['source_sha256']!=source:
        raise ValueError('coordinator allocation identity differs')
    gpus = os.environ.get('CUDA_VISIBLE_DEVICES','').split(',')
    if len(gpus)!=2 or len(set(gpus))!=2 or not all(gpus):
        raise ValueError('exactly two GPUs required')
    started = time.monotonic()
    frozen(root/'started.json',dict(source=source,job_id=identity['job_id'],
        utc=datetime.now(timezone.utc).isoformat(),limit_seconds=LIMIT,gpus=gpus))
    package(root)
    subprocess.run([sys.executable,'-m','venv',str(root/'venv')],check=True,timeout=60)
    python = root/'venv/bin/python'
    subprocess.run([str(python),'-m','pip','install','--disable-pip-version-check',
        '--no-input','--only-binary=:all:',*PACKAGES],check=True,timeout=900)
    rows,stopped = {},None
    for index in range(BLOCKS):
        cases = assignments(index)
        if LIMIT-(time.monotonic()-started)<max(case['stop_seconds'] for case in cases.values())+1500:
            stopped = 'insufficient complete-block time'
            break
        frozen(root/'assignments'/f'{index}.json',cases)
        stage(root,index,gpus,python,True,'lab.refinement_clock.worker')
        if index==0 and not (root/'freshness.json').is_file():
            raise ValueError('freshness gate absent')
        frozen(root/'blocks'/str(index)/'coordinator-gpu-gate.json',require_gpu_free_processes((os.getpid(),)))
        stage(root,index,gpus,python,False,'lab.refinement_clock.worker')
        rows[index] = read_rows(root,index,source)
        review = {}
        if index==1:
            review = gates.mechanism(rows)
        if index==9:
            review = gates.development(rows)
        if review and not review['passed']:
            stopped = 'mechanism gate failed' if index==1 else 'full-budget development gate failed'
        frozen(root/'decisions'/f'{index}.json',dict(source=source,index=index,
            continue_campaign=stopped is None,review=review,stopped=stopped))
        if stopped:
            break
    frozen(root/'science/summary.json',dict(status='success',source=source,
        completed_blocks=sorted(rows),stopped=stopped,review=gates.final(rows),
        promotion_authorized=False,elapsed_seconds=time.monotonic()-started,
        ended_at=datetime.now(timezone.utc).isoformat()))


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
