"""Frozen U/N pair on the previously unscored public topology 427."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/fresh-pair'
EXPERIMENT = 'FRESH-PAIR-001'
SECONDS = 14_400
BASE_HASH = 'c5a859bc45f1fdc8f5c9861dd49c3133bb4487ec07eb7cc50191f4d4ceaacb32'
METHODS = ('FIXED_U', 'NATIVE_N')


def assignment(index):
    if type(index) is not int or not 0 <= index < len(METHODS):
        raise ValueError('unregistered fresh-pair arm')
    return dict(index=index, method=METHODS[index], topology_seed=427,
                optimizer_seed=200109, proposal_seed=201109,
                seconds=SECONDS, scored_target=SECONDS, pilot=False)


def require_base(identity):
    if identity['base_hash'] != BASE_HASH or identity['topology_seed'] != 427:
        raise ValueError('reserved public base differs')
