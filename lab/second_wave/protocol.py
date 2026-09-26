"""Frozen second-wave methods, cases, horizons and exact predecessor jobs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT/'run_data/second-wave'
EXPERIMENT = 'SECOND-WAVE-001'
METHODS = ('REFINE', 'PORTFOLIO', 'DRIVE')
PARENTS = ('2912375', '2912377', '2912379')
TOPOLOGY_SEED = 426
OPTIMIZER_SEED = 200108
PROPOSAL_SEED = 201108
BASE_HASH = '138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d'
SECONDS = 14_400
PILOT_SECONDS = 2_400


def assignment(index, pilot=False):
    if type(index) is not int or not 0 <= index < 3 or type(pilot) is not bool:
        raise ValueError('unregistered second-wave arm')
    return dict(index=index, method=METHODS[index],
                topology_seed=TOPOLOGY_SEED, optimizer_seed=OPTIMIZER_SEED,
                proposal_seed=PROPOSAL_SEED, seconds=SECONDS,
                scored_target=PILOT_SECONDS if pilot else SECONDS, pilot=pilot)


def require_base(identity):
    if identity['base_hash'] != BASE_HASH:
        raise ValueError('second-wave base differs from measured controls')
