"""Prepare a source-safe one-hour deadline extension for NP only when the queue misses admission."""
import argparse
import json
from pathlib import Path

from lab.final_round_campaign.package import encoded
from .freeze import read_frozen, finish
from .specialize import change

ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'run_data/october2-20261002/device-relaunch-two'
REMOTE='/mnt/lustre/work/gehler/gfh527/learn2design/october2np-20261002-one'
CAMPAIGN='OCTOBER2NP-20261002'


def prepare(output):
    output=Path(output).resolve();output.mkdir(mode=0o700,parents=True,exist_ok=False)
    previous,members=read_frozen(PARENT)
    plan=json.loads(members['plan.json'])
    plan.update(campaign=CAMPAIGN,parent_source_sha256=previous['source_sha256'])
    plan['target']['remote_root']=REMOTE
    plan['lanes'].pop('SG')
    remaining=set(plan['lanes']['NP']['sequence'])
    plan['assignments']={k:v for k,v in plan['assignments'].items() if k in remaining}
    for name in list(members):
        if name.startswith('assignments/') and Path(name).stem not in remaining:members.pop(name)
    plan['schedule'].update(allocation_latest_start='2026-10-02T12:35:00+02:00',
        cluster_validation_finish_by='2026-10-03T03:00:00+02:00',
        cluster_validation_finish_by_berlin='2026-10-03T03:00:00+02:00',
        desired_finish='2026-10-03T01:00:00+02:00')
    for lane in plan['lanes'].values():lane['allocation_latest_start']=plan['schedule']['allocation_latest_start']
    plan['resources'].update(max_concurrent_gpus=1,max_allocated_gpu_seconds=52140,
        lane_allocation_seconds={'NP':51900},parent_terminal_GPU_seconds=44,
        parent_running_SGR_maximum_seconds=51900,aggregate_maximum_gpu_seconds=155984)
    plan['authority'].update(launch_requested=False,approval_required='explicit one-hour hard-finish extension; current launch request remains authorized within its old window')
    plan['amendment'].update(change='Same device-placement repair; one-hour admission/finish extension',
        reason='Infrastructure2934202 queue estimate12:21:29 is later than11:35 admission',
        expired_NP_job='2934204',preserved_running_SGR_job='2934203',new_hard_finish='2026-10-03T03:00:00+02:00')
    members['plan.json']=encoded(plan)
    members['parent-device-source-manifest.json']=(PARENT/'source-manifest.json').read_bytes()
    members['queue-delay-observation.json']=(ROOT/'run_data/october2-20261002/observations/device-relaunch-1133.json').read_bytes()
    dep=members['repo/lab/october2_campaign/deployment.py'].decode()
    dep=change(dep,"CAMPAIGN = 'OCTOBER2D-20261002'",'CAMPAIGN = '+repr(CAMPAIGN))
    dep=change(dep,"REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/october2d-20261002-two')",'REMOTE = Path('+repr(REMOTE)+')')
    dep=change(dep,"LANES = ('SG', 'NP')","LANES = ('NP',)")
    dep=change(dep,'ALLOCATION_SECONDS = 104040','ALLOCATION_SECONDS = 52140')
    members['repo/lab/october2_campaign/deployment.py']=dep.encode()
    driver=members['repo/lab/october2_campaign/driver.py'].decode()
    members['repo/lab/october2_campaign/driver.py']=change(driver,"LANES = ('SG', 'NP')","LANES = ('NP',)").encode()
    source=finish(output,members)
    (output/'authorization.json').write_bytes(encoded(dict(campaign=CAMPAIGN,source_sha256=source,authorized=False,
        reason='new hard finish03:00 requires explicit approval')))
    return dict(source_sha256=source,aggregate_maximum_gpu_seconds=155984,hard_finish='2026-10-03T03:00:00+02:00',authorized=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(prepare(parser.parse_args().output),indent=2))
