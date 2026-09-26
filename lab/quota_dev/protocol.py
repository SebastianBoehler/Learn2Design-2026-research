"""Three full-budget quota-policy development arms with matched retained controls."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/quota-dev'
EXPERIMENT = 'QUOTA-DEV-001'
SECONDS = 14_400
CASES = (
    (423, 200105, 201105, '9424a604bbd916215b980fc5189d46ebb25834b12d9ace187f79dcf4de8bf89a'),
    (425, 200107, 201107, '1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b'),
    (426, 200108, 201108, '138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d'),
)


def assignment(index):
    if type(index) is not int or not 0 <= index < len(CASES):
        raise ValueError('unregistered quota development arm')
    topology, optimizer, proposal, _ = CASES[index]
    return dict(index=index, method='Q', topology_seed=topology,
                optimizer_seed=optimizer, proposal_seed=proposal, seconds=SECONDS)


def require_base(index, identity):
    assignment(index)
    if identity['base_hash'] != CASES[index][3]:
        raise ValueError('development base differs from retained controls')


def compare(rows):
    """Descriptive matched effects; reused cases cannot authorize promotion."""
    import json
    import math
    if sorted(row['assignment']['index'] for row in rows) != list(range(3)):
        raise ValueError('incomplete development study')
    controls = json.loads((HERE/'controls.json').read_text())['controls']
    observed = {}
    for row in rows:
        case = assignment(row['assignment']['index'])
        if (row['assignment'] != case or row['method'] != 'Q' or
                row['status'] != 'success' or row['horizon'] != 'full14400' or
                not math.isfinite(row['loss']) or
                not SECONDS <= row['scored_seconds'] <= SECONDS+30):
            raise ValueError('invalid full-budget development row')
        require_base(case['index'], row['identity'])
        observed[case['topology_seed']] = row['loss']
    comparisons = {}
    for method in ('U', 'N', 'S'):
        effects = []
        for control in controls:
            if control['method'] != method:
                continue
            seed = control['topology_seed']
            q = observed[seed]
            effects.append(dict(topology_seed=seed, q=q, control=control['loss'],
                                delta=q-control['loss'],
                                control_result_sha256=control['result_sha256']))
        comparisons[method] = dict(effects=effects, count=len(effects),
            mean_delta=sum(effect['delta'] for effect in effects)/len(effects),
            worst_harm=max(effect['delta'] for effect in effects))
    return dict(comparisons=comparisons, promotion_authorized=False,
                scope='three reused A100 development cases; S comparator exists only on 425/426')
