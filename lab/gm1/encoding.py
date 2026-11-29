"""GM1 encoding: a UIFO design as a set of key tokens with role features and a two-channel value.

Token features come from the topology string alone (KL1's role reader, fused2/kl_sweep.py `role`), so different grids
share structure: property, component kind, the cell letters and port types the key touches, the mirror side and what
it faces, the 5x5 grid positions of the one or two units it names, and whether it is a tied length group.

Value channels (per key, from the bounded value x with fixed per-property bounds lb, ub; u = (x - lb)/(ub - lb)):
  c0 = -1 if u < 0.5 else +1                      the side of the box (nearer bound)
  c1 = log10 of the distance to that bound in u, mapped from [LOG_MIN, log10 0.5] to [-1, 1]
Decoding takes the bound from sign(c0) and the distance from c1, so a tuning written at the bound (PZ1: the lock must
sit at the bound, |t| = 360 (1 - 2 TUNING_SAT)) is exact in this chart (u-distance 2e-6), and small lengths and masses
get log resolution. `lock_snap` optionally writes every mirror tuning within LOCK_DEG of a multiple of 180 deg, and
every beamsplitter-centre tuning within LOCK_DEG of +-360, exactly at the +-360 bound (mirror tunings are 180-deg
periodic; a lock in mid-range is lost, PZ1 resmid).
"""
import re
import sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
if F2.is_dir() and str(F2) not in sys.path:  # on the cluster fused2 comes from PYTHONPATH
    sys.path.insert(0, str(F2))
from kl_sweep import role  # noqa: E402
from symmetry import turn_topology  # noqa: E402

BOUNDS = dict(reflectivity=(0.0, 1.0), tuning=(-360.0, 360.0), mass=(0.01, 200.0), db=(0.0, 10.0),
              angle=(-360.0, 360.0), length=(0.1, 4000.0), power=(0.0, 200.0))
PROPS = tuple(BOUNDS)
KINDS = ('port', 'center', 'port-mirror', 'cell-mirror', 'len-port', 'len-cells')
CELLS = tuple('ABCDEFGH')
PORTS = tuple('LSDH')
SIDES = tuple('lrtb')
FACES = PORTS + ('cell',)
LOG_MIN = -8.0
LOG_MAX = float(np.log10(0.5))
TUNING_SAT = 2e-6
LOCK_DEG = 0.01
# feature vocabulary sizes (index 0 = none)
VOCAB = dict(prop=len(PROPS), kind=len(KINDS), cell_a=len(CELLS) + 1, cell_b=len(CELLS) + 1, port=len(PORTS) + 1,
             side=len(SIDES) + 1, face=len(FACES) + 1, pos_a=26, pos_b=26, tied=2)
FEATURES = tuple(VOCAB)
_UNIT = re.compile(r"(?:center|boundary|ml|mr|mt|mb|m)(\d\d)")


def orbit_id(topology):
    """Canonical name of a topology's C4 orbit (lexicographically smallest quarter turn)."""
    out, cur = {topology}, topology
    for _ in range(3):
        cur = turn_topology(cur)
        out.add(cur)
    return min(out)


def prop_of(key):
    return 'length' if 'length' in key else key.split('|', 1)[1].strip("'")


def _pos(coord):
    return 1 + int(coord[0]) * 5 + int(coord[1])


def key_features(key, topology):
    """Integer feature vector (len(FEATURES)) of one parameter key on a topology."""
    r = role(key, topology)
    if r is None:
        raise ValueError(f'no role for {key!r} on {topology}')
    f = dict.fromkeys(FEATURES, 0)
    f['prop'] = PROPS.index(prop_of(key))
    left = key.split('|', 1)[0]
    f['tied'] = int(left.startswith('['))
    coords = [c for c in _UNIT.findall(left.split("'length'")[0] if f['tied'] else left)][:2]
    if coords:
        f['pos_a'] = _pos(coords[0])
    if len(coords) > 1:
        f['pos_b'] = _pos(coords[1])
    kind = r[1]
    if r[0] == 'length':
        kind = 'len-port' if r[1] == 'port' else 'len-cells'
    f['kind'] = KINDS.index(kind)
    if kind in ('port', 'port-mirror', 'len-port'):
        f['port'] = 1 + PORTS.index(r[2])
    elif kind == 'center':
        f['cell_a'] = 1 + CELLS.index(r[2])
    elif kind == 'cell-mirror':
        f['cell_a'], f['side'], f['face'] = 1 + CELLS.index(r[2]), 1 + SIDES.index(r[3]), 1 + FACES.index(r[4])
    else:  # len-cells
        f['cell_a'], f['cell_b'] = 1 + CELLS.index(r[2]), 1 + CELLS.index(r[3])
    return [f[k] for k in FEATURES]


def features(keys, topology):
    return np.array([key_features(k, topology) for k in keys], dtype=np.int32)


def bounds(keys):
    b = np.array([BOUNDS[prop_of(k)] for k in keys], dtype=np.float64)
    return b[:, 0], b[:, 1]


def encode(x, keys):
    """Bounded values -> (n, 2) channels."""
    lb, ub = bounds(keys)
    u = np.clip((np.asarray(x, np.float64) - lb) / (ub - lb), 0.0, 1.0)
    upper = u >= 0.5
    du = np.clip(np.where(upper, 1.0 - u, u), 10.0 ** LOG_MIN, 0.5)
    c1 = 2.0 * (np.log10(du) - LOG_MIN) / (LOG_MAX - LOG_MIN) - 1.0
    return np.stack([np.where(upper, 1.0, -1.0), c1], axis=-1)


def decode(c, keys, lock_snap=False):
    """(n, 2) channels -> bounded values in the box."""
    c = np.asarray(c, np.float64)
    lb, ub = bounds(keys)
    lg = LOG_MIN + (np.clip(c[:, 1], -1.0, 1.0) + 1.0) * 0.5 * (LOG_MAX - LOG_MIN)
    du = 10.0 ** lg
    u = np.where(c[:, 0] >= 0.0, 1.0 - du, du)
    x = lb + (ub - lb) * u
    if lock_snap:
        tun = np.array([prop_of(k) == 'tuning' for k in keys])
        centre = np.array(['center' in k for k in keys])
        off = np.abs(((x + 90.0) % 180.0) - 90.0)  # mirrors: 180-deg periodic
        off_c = 360.0 - np.abs(x)  # beamsplitter centres: only tighten locks already at the bound
        snap = tun & np.where(centre, off_c < LOCK_DEG, off < LOCK_DEG)
        sign = np.where(x >= 0.0, 1.0, -1.0)
        x = np.where(snap, sign * 360.0 * (1.0 - 2.0 * TUNING_SAT), x)
    return np.clip(x, lb, ub)
