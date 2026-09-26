"""Frozen methods, seeds, topology hashes and scored horizons."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/overnight-wave'
EXPERIMENT = 'OVERNIGHT-WAVE-001'
SECONDS = 14_400
PILOT_SECONDS = 2_400
METHODS = ('PORTFOLIO', 'MEMORY', 'NATIVE_TWIN')

CASES = {
    423: (200105, 201105, '9424a604bbd916215b980fc5189d46ebb25834b12d9ace187f79dcf4de8bf89a'),
    425: (200107, 201107, '1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b'),
    426: (200108, 201108, '138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d'),
}

# Each column is a serial lane. Only wave zero has mechanics pilots, on lanes 1/2.
TOPOLOGIES = ((426, 426, 426), (425, 425, 425), (423, 423, 423))
PILOTS = (1, 2)


def assignment(index, pilot=False):
    if type(index) is not int or not 0 <= index < 9 or type(pilot) is not bool:
        raise ValueError('unregistered overnight-wave arm')
    wave, lane = divmod(index, 3)
    if pilot and index not in PILOTS:
        raise ValueError('unregistered overnight-wave pilot')
    topology = TOPOLOGIES[wave][lane]
    optimizer_seed, proposal_seed, _ = CASES[topology]
    return dict(index=index, wave=wave, lane=lane, method=METHODS[lane],
                topology_seed=topology, optimizer_seed=optimizer_seed,
                proposal_seed=proposal_seed, seconds=SECONDS,
                scored_target=PILOT_SECONDS if pilot else SECONDS, pilot=pilot)


def require_base(index, identity):
    case = assignment(index)
    if identity['base_hash'] != CASES[case['topology_seed']][2]:
        raise ValueError('public base differs from retained matched controls')
