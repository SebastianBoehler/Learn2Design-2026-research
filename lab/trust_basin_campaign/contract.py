"""One new GPU, four full cases, strict October7 science/retention cutoffs."""
from datetime import datetime,timedelta
from pathlib import Path
from lab.final_round_campaign.deployment import IDENTITY,PYTHON,FLAGS,read,save,digest

CAMPAIGN = 'MTB-20261006'
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/mtb-20261006')
TARGET = dict(IDENTITY,ssh_alias='mlcloud-galvani',remote_root=str(REMOTE),runtime_executable=PYTHON)
KINDS = ('W1-manager','W1-infra','W1-P0')
LANE_SECONDS,CONTROLLER_SECONDS = 69600,108000
GPU_SECONDS = LANE_SECONDS+240
FINISH,SCIENCE_FINISH = '2026-10-07T20:00:00+02:00','2026-10-07T19:15:00+02:00'
LATEST = (datetime.fromisoformat(SCIENCE_FINISH)-timedelta(seconds=LANE_SECONDS)).isoformat()
HUMAN_QUOTE = 'One extra GPU; finish by October 7 at 20:00 Berlin, including retention; one extra GPU lane for this new method'
CASES = ('L1','L2','L3','W2L3')


def epoch(value):
    stamp=datetime.fromisoformat(value)
    if stamp.tzinfo is None:raise ValueError('timezone required')
    return stamp.timestamp()


def location(kind):
    if kind not in KINDS:raise ValueError('unknown own lane')
    return Path('allocations')/kind


def authority(source):
    return dict(campaign=CAMPAIGN,source_sha256=source,authorized=True,
        max_concurrent_gpus=1,combined_max_concurrent_gpus=6,max_allocated_gpu_seconds=GPU_SECONDS)


def supervisor_finish(started):
    return min(float(started)+CONTROLLER_SECONDS-240,epoch(SCIENCE_FINISH))


def validate_plan(plan):
    resources=dict(max_concurrent_gpus=1,combined_max_concurrent_gpus=6,
        max_allocated_gpu_seconds=GPU_SECONDS,controller_seconds=CONTROLLER_SECONDS,
        cpus_per_lane=4,memory_per_lane='32G')
    if (plan['campaign']!=CAMPAIGN or plan['target']!=TARGET or plan['finish_by']!=FINISH
            or plan['resources']!=resources or not plan['authority']['authorized']
            or plan['automatic_retries']!=0 or plan['automatic_replacements']!=0
            or plan['uploads'] or plan['remote_cleanup'] or set(plan['packages'])!={'MTB'}
            or tuple(plan['waves'])!=('W1',)):
        raise ValueError('own authority or resources differ')
    wave=plan['waves']['W1'];lane=wave['slots']['P0']
    if (wave['previous'] is not None or wave['finish_by']!=SCIENCE_FINISH
            or tuple(wave['slots'])!=('P0',) or tuple(r['case'] for r in wave['panel'])!=CASES
            or any(r['entry_eval_count']!=0 for r in wave['panel'])
            or lane['role']!='MTB' or lane['allocation_seconds']!=LANE_SECONDS
            or lane['latest_start']!=LATEST or lane['sequence']!=['MTB-Q',*[f'MTB-S{i}' for i in range(1,5)]]):
        raise ValueError('own four contexts, full horizons or admission cutoff differ')
    rows=[plan['assignments'][name] for name in lane['sequence']]
    if set(plan['assignments'])!=set(lane['sequence']):raise ValueError('extra own assignments')
    for i,row in enumerate(rows):
        q=i==0
        if (row['method']!='MTB' or row['qualification']!=q or row['budget_seconds']!=14400
                or row['package_sha256']!=plan['packages']['MTB']
                or (row['stop_seconds'],row['participant_runtime_cap_seconds'],row['validation_runtime_cap_seconds'])
                   !=((600,1440,60) if q else (14400,16200,600))):
            raise ValueError('own package, qualification or complete horizon differs')
    if (rows[0]['topology_seed'],rows[0]['optimizer_seed'])!=(143798382,506000):
        raise ValueError('own ten-source qualification differs')
    for row,base in zip(rows[1:],wave['panel']):
        if any(row[k]!=base[k] for k in ('case','topology_seed','optimizer_seed','base_hash')):
            raise ValueError('own selected context differs')
    if sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds'] for r in rows)+900!=LANE_SECONDS:
        raise ValueError('own accounting cap differs')
