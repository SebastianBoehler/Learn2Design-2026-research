"""GEN1 whole-design starts (fused2/gen_sweep.py), Nov 5.

    .venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider lab/tests/test_gen_sweep.py
"""
import json
import sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / '.journal/day-review-20261011/fused2'
sys.path.insert(0, str(F2))

import gen_sweep as G  # noqa: E402

TOPO = 'FDHBBHADF-SSSSSLLSLDLS'  # R3 c2


def setup():
    keys = json.load(open(F2 / 'data/nc1-20261031/raw/r3-c2.json'))['arms']['power']['keys']
    lib = json.load(open(F2 / 'assets/lib-v4.json'))['entries']
    lb, ub = np.zeros(len(keys)), np.ones(len(keys))
    tun = np.array([G.kind(k) == 'tuning' for k in keys])
    lb[tun], ub[tun] = -360.0, 360.0
    pools_role, _, _ = G.K.knowledge(lib, keys, TOPO)
    return keys, lib, lb, ub, tun, pools_role


def test_projection_keeps_a_donor_together():
    keys, lib, lb, ub, tun, pools_role = setup()
    P, cover = G.project(lib, keys, TOPO, pools_role, np.random.default_rng(0))
    own = {e['topology'] for e in lib} & G.B.own_orbit(TOPO)
    assert len(P) == sum(e['topology'] not in own for e in lib) and P.shape[1] == len(keys)
    assert 0.5 < cover.mean() <= 1.0
    donor = next(e for e in lib if e['topology'] not in own)
    vals = {}
    for k, v in donor['kv'].items():
        vals.setdefault(G.K.role(k, donor['topology']), set()).add(float(v))
    row = P[0]
    for i, k in enumerate(keys):
        r = G.K.role(k, TOPO)
        if r in vals:
            assert row[i] in vals[r]


def test_starts_respect_bounds_and_lock():
    keys, lib, lb, ub, tun, pools_role = setup()
    P, _ = G.project(lib, keys, TOPO, pools_role, np.random.default_rng(0))
    for arm in G.ARMS:
        x = G.write_starts(arm, P, keys, lb, ub, 64, np.random.default_rng(1))
        assert x.shape == (64, len(keys)) and np.all(x >= lb) and np.all(x <= ub) and np.all(np.isfinite(x))
        assert np.allclose(np.abs(x[:, tun]), 360.0 * (1.0 - 2.0 * G.TUNING_SAT))
    g = G.write_starts('gauss', P, keys, lb, ub, 4000, np.random.default_rng(2))
    d = G.write_starts('gaussdiag', P, keys, lb, ub, 4000, np.random.default_rng(2))
    off = lambda x: np.abs(np.corrcoef(x[:, ~tun], rowvar=False)[np.triu_indices((~tun).sum(), 1)])  # noqa: E731
    assert np.nanmean(off(g)) > np.nanmean(off(d))
