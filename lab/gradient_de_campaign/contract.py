"""Exact GADE authority, whole horizons and separate GPU accounting."""
from datetime import datetime
from pathlib import Path
from lab.final_round_campaign.deployment import IDENTITY, PYTHON, FLAGS, read, save, digest

CAMPAIGN = 'GADE-20261005'
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/gade-20261005')
TARGET = dict(IDENTITY, ssh_alias='mlcloud-galvani', remote_root=str(REMOTE), runtime_executable=PYTHON)
KINDS = ('W1-manager', 'W1-infra', 'W1-P0')
LANE_SECONDS = 153600
GPU_SECONDS = LANE_SECONDS + 240
CONTROLLER_SECONDS = 158400
FINISH = '2026-10-07T20:00:00+02:00'
SCIENCE_FINISH = '2026-10-07T19:15:00+02:00'
LATEST = '2026-10-06T00:35:00+02:00'
HUMAN_QUOTE = 'start this new fifth lane now; one extra GPU through October 7 20:00 Berlin, final 45 minutes validation and retention'


def epoch(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError('admission timestamp requires timezone')
    return stamp.timestamp()


def location(kind):
    if kind not in KINDS:
        raise ValueError('unregistered GADE lane task')
    return Path('allocations')/kind


def authority(source):
    return dict(campaign=CAMPAIGN, source_sha256=source, authorized=True,
        max_concurrent_gpus=1, combined_max_concurrent_gpus=5,
        max_allocated_gpu_seconds=GPU_SECONDS)


def supervisor_finish(started):
    return min(float(started)+CONTROLLER_SECONDS-240, epoch(SCIENCE_FINISH))


def validate_plan(plan):
    resources = dict(max_concurrent_gpus=1, combined_max_concurrent_gpus=5,
        max_allocated_gpu_seconds=GPU_SECONDS, controller_seconds=CONTROLLER_SECONDS,
        cpus_per_lane=4, memory_per_lane='32G')
    if (plan['campaign'] != CAMPAIGN or plan['target'] != TARGET
            or plan['finish_by'] != FINISH or plan['resources'] != resources
            or plan['automatic_retries'] != 0 or plan['automatic_replacements'] != 0
            or plan['uploads'] or plan['remote_cleanup'] or not plan['authority']['authorized']
            or tuple(plan['waves']) != ('W1',) or set(plan['packages']) != {'GADE'}):
        raise ValueError('GADE lane target/resource/authority differs')
    item = plan['waves']['W1']
    if (item['finish_by'] != SCIENCE_FINISH or item['previous'] is not None
            or tuple(item['slots']) != ('P0',) or len(item['panel']) != 9
            or any(r['entry_eval_count'] != 0 for r in item['panel'])
            or [r['case'] for r in item['panel']] !=
               [*[f'L{lane}' for lane in range(1,4)],
                *[f'W{wave}L{lane}' for wave in range(2,4) for lane in range(1,4)]]):
        raise ValueError('nine fixed-index historical contexts and independent succession required')
    lane = item['slots']['P0']
    rows = [plan['assignments'][name] for name in lane['sequence']]
    expected = ['GADE-Q', *[f'GADE-S{i}' for i in range(1,10)]]
    if (lane['role'] != 'GADE' or lane['allocation_seconds'] != LANE_SECONDS
            or lane['latest_start'] != LATEST or lane['sequence'] != expected
            or [r['qualification'] for r in rows] != [True]+[False]*9
            or set(lane['sequence']) != set(plan['assignments'])
            or sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds']
                   for r in rows)+900 != LANE_SECONDS):
        raise ValueError('one qualification and nine complete science stages required')
    for row in rows:
        if (row['method'] != 'GADE' or row['budget_seconds'] != 14400
                or row['package_sha256'] != plan['packages']['GADE']
                or (row['stop_seconds'],row['participant_runtime_cap_seconds'],
                    row['validation_runtime_cap_seconds']) !=
                    ((600,1440,60) if row['qualification'] else (14400,16200,600))):
            raise ValueError('exact method package or full horizon differs')
    if (rows[0]['topology_seed'], rows[0]['optimizer_seed']) != (143798382,505000):
        raise ValueError('separate ten-source qualification differs')
    for row,base in zip(rows[1:],item['panel']):
        if any(row[k] != base[k] for k in ('case','topology_seed','optimizer_seed','base_hash')):
            raise ValueError('predeclared context/order differs')
    if epoch(FINISH)-epoch(SCIENCE_FINISH) != 2700 or epoch(SCIENCE_FINISH)-epoch(LATEST) != LANE_SECONDS:
        raise ValueError('full-lane or final retention allowance differs')
