"""Frozen three-lane follow-up on already measured development cases."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/followup-wave'
EXPERIMENT = 'FOLLOWUP-WAVE-001'
SECONDS = 14_400
PILOT_SECONDS = 2_400

# Rows are planning waves; each column is an independent serial Slurm lane.
WAVES = (
    (('POWER_REDISTRIBUTION', 425), ('NATIVE_N', 425), ('FIXED_U', 425)),
    (('FAITHFUL_DONOR', 423), ('PORTFOLIO', 423), ('FIXED_U', 423)),
    (('FAITHFUL_DONOR', 426), ('PORTFOLIO', 426), ('NATIVE_N', 426)),
)
PILOTS = (0,)
CASES = {
    423: (200105, 201105, '9424a604bbd916215b980fc5189d46ebb25834b12d9ace187f79dcf4de8bf89a'),
    425: (200107, 201107, '1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b'),
    426: (200108, 201108, '138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d'),
}


def assignment(index, pilot=False):
    if type(index) is not int or not 0 <= index < 9 or type(pilot) is not bool:
        raise ValueError('unregistered follow-up arm')
    if pilot and index not in PILOTS:
        raise ValueError('unregistered follow-up pilot')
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


def feasible_best(curve, target):
    """Score only logged feasible values inside the registered horizon."""
    return min((loss for event in curve if event['seconds'] <= target
                for loss, feasible in zip(event['losses'], event['feasible'], strict=True)
                if feasible and loss is not None), default=None)
