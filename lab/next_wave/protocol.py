"""Approved three-lane development contrast on previously measured cases."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/next-wave'
EXPERIMENT = 'NEXT-WAVE-001'
SECONDS = 14_400
PILOT_SECONDS = 2_400
WAVES = (
    (('UPDATE_COOLING', 426), ('PORTFOLIO', 426), ('FIXED_U', 426)),
    (('UPDATE_COOLING', 425), ('LOOKAHEAD', 425), ('ROUTING', 425)),
)
PILOTS = (0, 4, 5)
CASES = {
    425: (200107, 201107, '1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b'),
    426: (200108, 201108, '138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d'),
}


def assignment(index, pilot=False):
    if type(index) is not int or not 0 <= index < 6 or type(pilot) is not bool:
        raise ValueError('unregistered next-wave arm')
    if pilot and index not in PILOTS:
        raise ValueError('unregistered next-wave pilot')
    wave, lane = divmod(index, 3)
    method, topology = WAVES[wave][lane]
    optimizer, proposal, _ = CASES[topology]
    return dict(index=index, wave=wave, lane=lane, method=method,
                topology_seed=topology, optimizer_seed=optimizer,
                proposal_seed=proposal, seconds=SECONDS,
                scored_target=PILOT_SECONDS if pilot else SECONDS, pilot=pilot)


def require_base(index, identity):
    topology = assignment(index)['topology_seed']
    if identity['base_hash'] != CASES[topology][2]:
        raise ValueError('public base differs from retained control')
