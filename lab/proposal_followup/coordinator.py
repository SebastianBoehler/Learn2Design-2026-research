"""Finite one-arm lanes and prospectively gated sequential follow-up pairs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.identity import verify
from .protocol import decision,enough_time
from .validate import validated


def bound(root,allocation):
    source=verify(root)
    row=json.loads((root/allocation/'identity.json').read_text())
    if any(row[k]!=v for k,v in dict(source_sha256=source,job_id=os.environ['SLURM_JOB_ID'],
                                      cluster='galvani',user='gfh527',account='gehler').items()):
        raise ValueError('allocation owner/source differs')
    return source


def gate(root):
    from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler
    source=bound(root,'batch-gate')
    deployment=json.loads((root/'batch-jobs.json').read_text())
    if deployment['source']!=source or len(deployment['jobs'])!=4:raise ValueError('unbound first wave')
    rows=[]
    for index,job in enumerate(deployment['jobs']):
        identity=json.loads((root/f'lane-{index}'/'identity.json').read_text())
        if identity['job_id']!=job or identity['source_sha256']!=source:raise ValueError('lane identity changed')
        accounting=SubprocessSlurmScheduler().accounting(job)
        if accounting is None or any(getattr(accounting,k)!=identity[k] for k in ('user','cluster','account','job_name')):
            raise ValueError('lane accounting identity differs')
        if accounting.state!='COMPLETED' or accounting.exit_code!='0:0':
            result=dict(families={m:dict(run=False,reason='first-wave failure') for m in ('U','D')},job_id=job)
            frozen(root/'batch-gate/result.json',dict(source=source,**result));return
        rows.append(validated(root/'arms'/str(index),source,index))
    frozen(root/'batch-gate/result.json',dict(source=source,**decision(rows)))


def run(root,lane):
    allocation=f'lane-{lane}'
    source=bound(root,allocation)
    if not 0<=lane<6:raise ValueError('unregistered lane')
    if lane>=4:
        plan=json.loads((root/'batch-gate/result.json').read_text())
        if plan['source']!=source:raise ValueError('unbound follow-up gate')
        plan=plan['families']['U' if lane==4 else 'D']
        if not plan['run']:
            frozen(root/allocation/'result.json',dict(status='skipped',source=source,reason=plan['reason']));return
    indices=[lane] if lane<4 else list(range(4+(lane-4)*2,6+(lane-4)*2))
    if not enough_time(len(indices)):
        frozen(root/allocation/'result.json',dict(status='skipped',source=source,reason='insufficient full-budget time before deadline'));return
    rows=[]
    for offset,index in enumerate(indices):
        if not enough_time(len(indices)-offset):raise ValueError('deadline prevents remaining full-budget arms')
        subprocess.run([sys.executable,'-m','lab.proposal_followup.worker','--root',str(root),
                        '--index',str(index),'--allocation',allocation],check=True)
        rows.append(validated(root/'arms'/str(index),source,index))
    frozen(root/allocation/'result.json',dict(status='success',source=source,
        arms=[dict(index=r['assignment']['index'],method=r['method'],loss=r['loss']) for r in rows],
        promotion_authorized=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    p.add_argument('--lane',type=int);p.add_argument('--gate',action='store_true');a=p.parse_args()
    gate(a.root) if a.gate else run(a.root,a.lane)
