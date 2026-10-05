"""Twelve frozen assignments; only the preregistered mechanics choice may vary."""
import json
from pathlib import Path
from lab.fresh_panel_fu.protocol import feasible_best

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/night-refine'
EXPERIMENT = 'NIGHT-REFINE-001'
SECONDS = 14400
TARGET = dict(ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527',
              account='gehler', partition='a100-galvani', qos='normal')
GRID = [('S', 'C2'), ('P', 'C2'), ('S', 'C3'), ('P', 'C3'),
        ('Q', 'C2'), ('Q', 'C3'), ('S', 'N1'), ('P', 'N1'),
        ('Q', 'N1'), ('S', 'N2'), ('P', 'N2'), ('Q', 'N2')]
ALTERNATIVE = {4: ('S', 'N3'), 5: ('P', 'N3'), 8: ('S', 'N4'), 11: ('P', 'N4')}


def assignment(index, choice='coupled', mechanics=False):
    if type(index) is not int or choice not in ('coupled', 'power'):
        raise ValueError('unregistered assignment')
    if mechanics:
        if not 0 <= index < 4:
            raise ValueError('unregistered mechanics')
        method, case_id = ('P' if index < 2 else 'Q'), ('C2' if index % 2 == 0 else 'C3')
    else:
        if not 0 <= index < 12:
            raise ValueError('unregistered full arm')
        method, case_id = ALTERNATIVE.get(index, GRID[index]) if choice == 'power' else GRID[index]
    base = json.loads((HERE / 'bases.json').read_text())['cases'][case_id]
    return dict(index=index, lane=index % 4, wave=index // 4, case_id=case_id,
        method=method, **{k: base[k] for k in ('topology_seed', 'optimizer_seed', 'proposal_seed', 'base_hash')},
        seconds=SECONDS, scored_target=SECONDS, pilot=mechanics,
        stop_seconds=600 if mechanics else SECONDS)


def require_base(case, identity):
    for key in ('topology_seed', 'optimizer_seed', 'proposal_seed', 'base_hash'):
        if identity.get(key) != case[key]:
            raise ValueError('public base differs: ' + key)
    if case['topology_seed'] == 428:
        raise ValueError('excluded topology')


def read_decision(root, source):
    row = json.loads((root / 'decision.json').read_text())
    if (row.get('source') != source or row.get('choice') not in ('coupled', 'power')
            or row.get('science_arms') != 12 or row.get('full_endpoints_observed') != 0
            or row['assignments'] != [assignment(i, row['choice']) for i in range(12)]):
        raise ValueError('frozen overnight decision differs')
    return row


def authorization():
    return dict(experiment=EXPERIMENT, science_arms=12, science_scored_seconds=SECONDS,
        maximum_concurrency=4, mechanics_arms=4, mechanics_scored_seconds=600,
        infrastructure_arms=1, no_automatic_retry=True, no_requeue=True,
        codabench_submission_change=False, topology428=False, exclude_nodes=['galvani-cn205'],
        choices=['coupled', 'power'], **TARGET)


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    if row != authorization():
        raise ValueError('overnight authorization differs')
    return row
