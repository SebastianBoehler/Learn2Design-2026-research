"""Exact authorized target, horizon, concurrency and wave admission contract."""
from datetime import datetime
from pathlib import Path

from lab.final_round_campaign.deployment import IDENTITY, PYTHON, FLAGS, read, save, digest

CAMPAIGN = 'OCTOBER3B-20261003'
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/october3b-20261003-through7')
TARGET = dict(IDENTITY, ssh_alias='mlcloud-galvani', remote_root=str(REMOTE),
              runtime_executable=PYTHON)
WAVES = ('W1', 'W2', 'W3', 'W4')
SLOTS = ('P0', 'P1', 'P2', 'P3')
METHODS = ('N', 'SG', 'NP')
PACKAGES = dict(N='3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96',
    SG='dd17e7da9408be50b3ac140a7e6d0ee8253619e17ac0b06f337cdde3a8637e24',
    NP='25214a283e9fd4d33ccc61f62ded0b08f1f47d8a7637ef2ccaf4b16e189884a3')
GPU_SECONDS = 4 * 280140
FINISH = '2026-10-07T23:59:59+02:00'
ENDS = ('2026-10-04T06:00:00+02:00', '2026-10-05T10:00:00+02:00',
        '2026-10-06T14:00:00+02:00', '2026-10-07T23:14:59+02:00')
BEGINS = ('2026-10-03T02:00:00', '2026-10-04T00:00:00',
          '2026-10-05T00:00:00', '2026-10-06T00:00:00')
KINDS = tuple(w+'-'+k for w in WAVES for k in ('manager', 'infra', *SLOTS))


def epoch(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError('admission timestamp requires timezone')
    return stamp.timestamp()


def location(kind):
    if kind not in KINDS:
        raise ValueError('unregistered campaign task')
    return Path('allocations') / kind


def validate_plan(plan):
    if (plan['campaign'] != CAMPAIGN or plan['target'] != TARGET
            or plan['finish_by'] != FINISH or tuple(plan['waves']) != WAVES
            or plan['resources'] != dict(max_concurrent_gpus=4,
                max_allocated_gpu_seconds=GPU_SECONDS, controller_seconds=172800,
                cpus_per_lane=4, memory_per_lane='32G')
            or not plan['authority']['authorized'] or plan['automatic_retries'] != 0
            or plan['automatic_replacements'] != 0 or plan['uploads'] or plan['remote_cleanup']):
        raise ValueError('authorized campaign target/resource contract differs')
    seen = []
    for index, (wave, item) in enumerate(plan['waves'].items()):
        if (item['finish_by'] != ENDS[index] or item['manager_begin'] != BEGINS[index]
                or item['previous'] != (WAVES[index-1] if index else None)
                or tuple(item['slots']) != SLOTS):
            raise ValueError('wave order/cutoff differs')
        panel = {r['case']: r for r in item['panel']}
        if len(panel) != 4 or any(r['entry_eval_count'] != 0 for r in panel.values()):
            raise ValueError('four unscored physical contexts required')
        for slot, lane in item['slots'].items():
            role = (*METHODS, 'R')[(SLOTS.index(slot)-index) % 4]
            rows = [plan['assignments'][a] for a in lane['sequence']]
            q = [r for r in rows if r['qualification']]
            science = [r for r in rows if not r['qualification']]
            cap = 71100 if role == 'R' else 69600
            if (lane['role'] != role or lane['allocation_seconds'] != cap
                    or epoch(item['finish_by'])-epoch(lane['latest_start']) != cap
                    or len(q) != (2 if role == 'R' else 1) or len(science) != 4
                    or rows != q+science
                    or sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds']
                           for r in rows)+900 != cap
                    or {r['method'] for r in q} != {r['method'] for r in science}):
                raise ValueError('complete lane schedule differs')
            for row in rows:
                if (row['budget_seconds'] != 14400 or row['package_sha256'] != plan['packages'][row['method']]
                        or (row['stop_seconds'],row['participant_runtime_cap_seconds'],
                            row['validation_runtime_cap_seconds']) !=
                            ((600,1440,60) if row['qualification'] else (14400,16200,600))):
                    raise ValueError('package or full horizon differs')
            for row in science:
                base = panel[row['case']]
                if any(row[k] != base[k] for k in ('topology_seed','base_hash')):
                    raise ValueError('physical context differs')
            expected = ([(r['case'], role, r['optimizer_seed']) for r in item['panel']]
                if role != 'R' else [(item['panel'][i]['case'], m, item['panel'][i]['repeat_optimizer_seed'])
                    for i,m in ((0,'N'),(0,'SG'),(1,'SG'),(1,'N'))])
            if [(r['case'],r['method'],r['optimizer_seed']) for r in science] != expected:
                raise ValueError('paired seeds/order differ')
            seen.extend(lane['sequence'])
    if len(seen) != len(set(seen)) or set(seen) != set(plan['assignments']):
        raise ValueError('duplicate/unassigned arm')
    if plan['packages'] != PACKAGES:
        raise ValueError('exact retained comparator packages differ')
    if len({r['topology_seed'] for w in plan['waves'].values() for r in w['panel']})!=16:
        raise ValueError('sixteen distinct unfiltered physical contexts required')
