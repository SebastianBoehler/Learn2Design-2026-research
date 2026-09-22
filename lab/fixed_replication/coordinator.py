"""Complete finite arm lists; dependencies enforce at most two concurrent GPUs."""
import argparse
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .protocol import enough_time,lane_indices,paired
from .validate import validated


def run(root,lane):
    allocation=f'lane-{lane}';source=bound(root,allocation);indices=lane_indices(lane)
    if not enough_time(len(indices)):
        frozen(root/allocation/'result.json',dict(status='skipped',source=source,
            reason='insufficient full-budget time before deadline'));return
    rows=[]
    for offset,index in enumerate(indices):
        if not enough_time(len(indices)-offset):raise ValueError('remaining full budgets no longer fit')
        subprocess.run([sys.executable,'-m','lab.fixed_replication.worker','--root',str(root),
            '--index',str(index),'--allocation',allocation],check=True)
        rows.append(validated(root/'arms'/str(index),source,index))
    result=dict(status='success',source=source,
        arms=[dict(index=r['assignment']['index'],method=r['method'],loss=r['loss']) for r in rows],
        promotion_authorized=False)
    if len(rows)==2:result['paired']=paired(rows)
    frozen(root/allocation/'result.json',result)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    p.add_argument('--lane',type=int,required=True);a=p.parse_args();run(a.root,a.lane)
