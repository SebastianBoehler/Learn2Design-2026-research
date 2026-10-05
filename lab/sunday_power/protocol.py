"""Exact arms and alternatives fixed before Sunday endpoint observation."""
import json
from pathlib import Path

from lab.fresh_panel_fu.protocol import assignment as control_case
from lab.fresh_panel_fu.protocol import feasible_best, require_base as _require_base

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/sunday-power'
EXPERIMENT = 'SUNDAY-POWER-001'
SECONDS = 14_400
MECHANICS_SECONDS = 600
TARGET = dict(ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527',
              account='gehler', partition='a100-galvani', qos='normal')


def assignment(index, choice='tangent', mechanics=False):
    if choice not in ('tangent', 'repeat') or type(index) is not int:
        raise ValueError('unregistered Sunday assignment')
    if mechanics:
        if not 0 <= index < 4:
            raise ValueError('unregistered mechanics allocation')
        case_id, method, repeat, lane = 2 + index % 2, 'A' if index < 2 else 'B', 0, index
    else:
        if not 0 <= index < 8:
            raise ValueError('unregistered full allocation')
        lane = index % 4
        case_id = index if index < 4 else (2, 3, 2, 3)[lane]
        method = 'B' if choice == 'tangent' and index >= 6 else 'A'
        if choice == 'repeat' and index >= 6:
            case_id = index - 6
        repeat = int(index >= 4 and method == 'A')
    case = control_case(2 * case_id)
    case.update(index=index, lane=lane, case_id=case_id, method=method,
        repeat=repeat, seconds=SECONDS, scored_target=SECONDS,
        pilot=mechanics, stop_seconds=MECHANICS_SECONDS if mechanics else SECONDS)
    return case


def require_base(case, identity):
    _require_base(2 * case['case_id'], identity)


def read_decision(root, source):
    row = json.loads((root / 'decision.json').read_text())
    if (row.get('source') != source or row.get('choice') not in ('tangent', 'repeat')
            or row.get('science_arms') != 8 or row.get('full_endpoints_observed') != 0):
        raise ValueError('Sunday launch decision differs')
    expected = [assignment(i, row['choice']) for i in range(8)]
    if row.get('assignments') != expected:
        raise ValueError('Sunday arm census differs')
    return row


def authorization():
    return dict(experiment=EXPERIMENT, control_campaign='FRESH-PANEL-001',
        science_arms=8, science_scored_seconds=SECONDS, maximum_concurrency=4,
        mechanics_arms=4, mechanics_scored_seconds=MECHANICS_SECONDS,
        infrastructure_arms=1, no_automatic_retry=True, no_requeue=True,
        codabench_submission_change=False, topology428=False,
        choices=['tangent', 'repeat'], **TARGET)


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    if row != authorization():
        raise ValueError('Sunday authorization differs')
    return row
