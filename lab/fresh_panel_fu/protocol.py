"""Eight exact F/U assignments matched to frozen fresh-panel S controls."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/fresh-panel-fu'
EXPERIMENT = 'FRESH-PANEL-FU-001'
SECONDS = 14_400
METHODS = ('FIXED_U', 'FAITHFUL_DONOR')
BASES = ROOT / 'lab/fresh_panel/bases.json'
CONTROLS = ROOT / 'lab/fresh_panel_h/controls.json'
BASES_SHA256 = 'c62ba3663b3b3a2f497c6552149e1d2c9ccdbf5884bdc140af10785fab1d49ef'
CONTROLS_SHA256 = 'ef09a9d0d6ebce16ca3dc7497d718352cbe6dc1d1500b5ab55c3d358f0f47709'


def _frozen(path, expected):
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != expected:
        raise ValueError('matched public control file differs: ' + path.name)
    return json.loads(blob)


def assignment(index):
    if type(index) is not int or not 0 <= index < 8:
        raise ValueError('unregistered F/U arm')
    lane, order = divmod(index, 2)
    base = _frozen(BASES, BASES_SHA256)['cases'][str(lane)]
    controls = _frozen(CONTROLS, CONTROLS_SHA256)
    if controls['bases_sha256'] != BASES_SHA256:
        raise ValueError('S controls have different public bases')
    s = controls['controls'][str(2 * lane)]
    return dict(index=index, lane=lane, method=METHODS[order],
        topology_seed=base['topology_seed'], optimizer_seed=base['optimizer_seed'],
        proposal_seed=base['proposal_seed'], base_hash=base['base_hash'],
        s_job_id=s['job_id'], s_result_sha256=s['result_sha256'],
        s_loss=s['loss'], seconds=SECONDS, scored_target=SECONDS, pilot=False)


def require_base(index, identity):
    case = assignment(index)
    for field in ('topology_seed', 'optimizer_seed', 'proposal_seed', 'base_hash'):
        if identity.get(field) != case[field]:
            raise ValueError('matched public base differs: ' + field)


def feasible_best(curve):
    best = math.inf
    for event in curve:
        if event['seconds'] > SECONDS:
            continue
        for loss, feasible in zip(event['losses'], event['feasible'], strict=True):
            if feasible and loss is not None:
                best = min(best, loss)
    return None if not math.isfinite(best) else best
