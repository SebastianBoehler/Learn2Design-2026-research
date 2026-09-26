"""Eight registered full-budget arms in four serial matched lanes."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/fresh-panel'
EXPERIMENT = 'FRESH-PANEL-001'
SECONDS = 14_400
TOPOLOGIES = (1805214274, 1798703776, 2066915355, 1773210922)
OPTIMIZERS = (1165433077, 874347752, 528124577, 2014637675)
PROPOSALS = (209419728, 860463608, 100408136, 1929130604)
METHODS = ('S', 'H')


def assignment(index):
    if type(index) is not int or not 0 <= index < 8:
        raise ValueError('unregistered fresh-panel arm')
    lane, order = divmod(index, 2)
    return dict(index=index, lane=lane, order=order,
                method=METHODS[order], topology_seed=TOPOLOGIES[lane],
                optimizer_seed=OPTIMIZERS[lane], proposal_seed=PROPOSALS[lane],
                seconds=SECONDS, scored_target=SECONDS, pilot=False)


def require_base(index, identity):
    import json
    expected = json.loads((HERE / 'bases.json').read_text())['cases'][str(index // 2)]
    case = assignment(index)
    if (identity['base_hash'] != expected['base_hash'] or
            identity['topology_seed'] != case['topology_seed'] or
            identity['optimizer_seed'] != case['optimizer_seed'] or
            identity['proposal_seed'] != case['proposal_seed']):
        raise ValueError('reserved public base differs')
