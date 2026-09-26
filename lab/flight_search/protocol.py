"""Three fixed lanes: development, untouched controls, untouched candidates."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/flight-search'
EXPERIMENT = 'FLIGHT-SEARCH-001'
METHODS = ('DE', 'COUPLING', 'JOINT')
CONTROLS = ('N', 'U', 'S')
FRESH_SEEDS = (425, 426)
SECONDS = 14400
PILOT_SECONDS = 600
DEADLINE_UTC = '2026-09-24T08:00:00+00:00'


def assignment(index):
    if type(index) is not int or not 0 <= index < 18:
        raise ValueError('unregistered flight arm')
    stage, lane = divmod(index, 3)
    method = CONTROLS[lane] if stage in (2, 3) else METHODS[lane]
    topology = (423, 424, 425, 426, 425, 426)[stage]
    return dict(index=index, method=method, topology_seed=topology,
                optimizer_seed=199682 + topology, proposal_seed=200682 + topology,
                seconds=SECONDS)


def predecessor(index):
    assignment(index)
    return index - 3 if index >= 3 else None


def compare(rows):
    if sorted(r['assignment']['index'] for r in rows) != list(range(18)):
        raise ValueError('incomplete flight panel')
    lookup = {(r['method'], r['assignment']['topology_seed']):r['loss'] for r in rows}
    results = {}
    for method in METHODS:
        effects = {}
        for control in CONTROLS:
            delta = [lookup[method, s] - lookup[control, s] for s in FRESH_SEEDS]
            effects[control] = dict(deltas=delta, mean=sum(delta)/2, worst_harm=max(delta))
        results[method] = effects
    return dict(untouched_pair=results, promotion_authorized=False,
                scope='two reserved cases; single optimizer seed per case; no rank forecast')
