"""Choose the predeclared tangent/repeat alternative before any full run."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from .protocol import ROOT, RUN, assignment, read_decision
from .retention import capture
from .validate import validated


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matched_initializer(row, directory):
    control = ROOT / 'run_data/fresh-panel/failed-raw-20260926/arms' / str(2 * int(row['assignment']['case_id'][1:]))
    prior = json.loads((control / 'result.json').read_text())
    with np.load(directory / row['selected_starts']['file'], allow_pickle=False) as current:
        with np.load(control / prior['selected_starts']['file'], allow_pickle=False) as previous:
            if not np.array_equal(current['candidates'], previous['candidates']):
                raise ValueError('Overnight initializer differs from retained S control')


def verify_readiness(decision):
    required = range(4) if decision['choice'] == 'coupled' else range(2)
    for index in range(4):
        path = RUN / f'retention-mechanics-{index}.json'
        if digest(path) != decision['mechanics_receipts'][str(index)]:
            raise ValueError('mechanics receipt changed')
        receipt = json.loads(path.read_text())
        if index not in required:
            continue
        if receipt['source'] != decision['source'] or receipt['status'] != 'validated':
            raise ValueError('required mechanics gate failed')
        directory = Path(receipt['raw_directory'])
        row = validated(directory, decision['source'], assignment(index, mechanics=True))
        matched_initializer(row, directory)


def decide():
    deployment = json.loads((RUN / 'deployment.json').read_text())
    if any(key.startswith('arm-') for key in deployment['jobs']):
        raise ValueError('full science already registered; decision cannot change')
    local, source = Path(deployment['local_root']), deployment['source']
    if (local / 'decision.json').exists():
        decision = read_decision(local, source)
        verify_readiness(decision)
        return decision
    receipts = {i: capture(f'mechanics-{i}') for i in range(4)}
    if any(receipts[i]['status'] != 'validated' for i in (0, 1)):
        raise ValueError('P mechanics failed; no full science authorized by this gate')
    choice = 'coupled' if all(receipts[i]['status'] == 'validated' for i in (2, 3)) else 'power'
    decision = dict(source=source, choice=choice, science_arms=12, full_endpoints_observed=0,
        assignments=[assignment(i, choice) for i in range(12)],
        mechanics_receipts={str(i): digest(RUN / f'retention-mechanics-{i}.json') for i in range(4)},
        reason='Both Q mechanics passed' if choice == 'coupled' else 'Q readiness failed; use preregistered six S/P pairs',
        at=datetime.now(timezone.utc).isoformat())
    verify_readiness(decision)
    frozen(local / 'decision.json', decision)
    frozen(RUN / 'decision.json', decision)
    return decision


if __name__ == '__main__':
    print(json.dumps(decide(), indent=2))
