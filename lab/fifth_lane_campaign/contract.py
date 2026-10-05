"""Exact fifth-lane authority, complete horizons and independent accounting."""
from datetime import datetime, timedelta
from pathlib import Path
from lab.final_round_campaign.deployment import IDENTITY, PYTHON, FLAGS, read, save, digest

CAMPAIGN = 'FIFTH-20261003'
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/fifth-20261003')
TARGET = dict(IDENTITY, ssh_alias='mlcloud-galvani', remote_root=str(REMOTE), runtime_executable=PYTHON)
KINDS = ('W1-manager', 'W1-infra', 'W1-P0')
LANE_SECONDS = 52800
GPU_SECONDS = LANE_SECONDS + 240
FINISH = '2026-10-04T16:00:00+02:00'
SCIENCE_FINISH = '2026-10-04T15:15:00+02:00'
LATEST = (datetime.fromisoformat(SCIENCE_FINISH)-timedelta(seconds=LANE_SECONDS)).isoformat()


def epoch(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError('admission timestamp requires timezone')
    return stamp.timestamp()


def location(kind):
    if kind not in KINDS:
        raise ValueError('unregistered fifth-lane task')
    return Path('allocations')/kind


def authority(source):
    return dict(campaign=CAMPAIGN, source_sha256=source, authorized=True,
        max_concurrent_gpus=1, combined_max_concurrent_gpus=5,
        max_allocated_gpu_seconds=GPU_SECONDS)


def validate_plan(plan):
    if (plan['campaign'] != CAMPAIGN or plan['target'] != TARGET or plan['finish_by'] != FINISH
            or plan['resources'] != dict(max_concurrent_gpus=1,combined_max_concurrent_gpus=5,
                max_allocated_gpu_seconds=GPU_SECONDS,controller_seconds=86400,
                cpus_per_lane=4,memory_per_lane='32G')
            or plan['automatic_retries'] != 0 or plan['automatic_replacements'] != 0
            or plan['uploads'] or plan['remote_cleanup'] or not plan['authority']['authorized']
            or tuple(plan['waves']) != ('W1',) or set(plan['packages']) != {'F5'}):
        raise ValueError('fifth-lane target/resource/authority differs')
    item = plan['waves']['W1']
    if (item['finish_by'] != SCIENCE_FINISH or item['previous'] is not None
            or tuple(item['slots']) != ('P0',) or len(item['panel']) != 3
            or any(r['entry_eval_count'] != 0 for r in item['panel'])):
        raise ValueError('three unscored contexts and independent succession required')
    lane = item['slots']['P0']
    rows = [plan['assignments'][name] for name in lane['sequence']]
    if (lane['role'] != 'F5' or lane['allocation_seconds'] != LANE_SECONDS
            or lane['latest_start'] != LATEST or len(rows) != 4
            or [r['qualification'] for r in rows] != [True,False,False,False]
            or len(set(lane['sequence'])) != 4 or set(lane['sequence']) != set(plan['assignments'])
            or sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds']
                   for r in rows)+900 != LANE_SECONDS):
        raise ValueError('one qualification and three complete science stages required')
    for row in rows:
        if (row['method'] != 'F5' or row['budget_seconds'] != 14400
                or row['package_sha256'] != plan['packages']['F5']
                or (row['stop_seconds'],row['participant_runtime_cap_seconds'],
                    row['validation_runtime_cap_seconds']) !=
                    ((600,1440,60) if row['qualification'] else (14400,16200,600))):
            raise ValueError('exact method package or full horizon differs')
    for row,base in zip(rows[1:],item['panel']):
        if any(row[k] != base[k] for k in ('case','topology_seed','optimizer_seed','base_hash')):
            raise ValueError('predeclared context/order differs')
    if epoch(FINISH)-epoch(SCIENCE_FINISH) != 2700:
        raise ValueError('final retention allowance differs')
