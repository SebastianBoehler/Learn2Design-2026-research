"""NB1 neighbourhood draws in UIFO (fused2/nbhd_sweep.py), Nov 6.

    .venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider lab/tests/test_nbhd_sweep.py
"""
import json
import sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / '.journal/day-review-20261011/fused2'
sys.path.insert(0, str(F2))

import nbhd_sweep as N  # noqa: E402

TOPO = 'FDHBBHADF-SSSSSLLSLDLS'  # R3 c2


def setup():
    keys = json.load(open(F2 / 'data/nc1-20261031/raw/r3-c2.json'))['arms']['power']['keys']
    lib = json.load(open(F2 / 'assets/lib-v4.json'))['entries']
    lb, ub = np.zeros(len(keys)), np.ones(len(keys))
    tun = np.array([N.kind(k) == 'tuning' for k in keys])
    lb[tun], ub[tun] = -360.0, 360.0
    pools_role, _, _ = N.K.knowledge(lib, keys, TOPO)
    P, _ = N.G.project(lib, keys, TOPO, pools_role, np.random.default_rng(0))
    lb[~tun], ub[~tun] = P[:, ~tun].min(0) - 1.0, P[:, ~tun].max(0) + 1.0  # every donor value inside the box
    return keys, lb, ub, tun, P


def test_neighbours_start_with_self_and_starts_respect_lock():
    keys, lb, ub, tun, P = setup()
    near = N.neighbours(P, keys, lb, ub, 8)
    assert near.shape == (len(P), 8) and np.all(near[:, 0] == np.arange(len(P)))
    for arm in N.M:
        x = N.write_starts(arm, P, keys, lb, ub, 64, np.random.default_rng(1))
        assert x.shape == (64, len(keys)) and np.all(x >= lb) and np.all(x <= ub) and np.all(np.isfinite(x))
        assert np.allclose(np.abs(x[:, tun]), 360.0 * (1.0 - 2.0 * N.G.TUNING_SAT))


def test_local_draws_come_from_the_anchor_neighbourhood():
    keys, lb, ub, tun, P = setup()
    rng = np.random.default_rng(2)
    x = N.write_starts('local8', P, keys, lb, ub, len(P), rng)
    near = N.neighbours(P, keys, lb, ub, 8)
    anchors = np.random.default_rng(2).permutation(len(P))  # write_starts draws the permutation first
    for r in range(0, len(P), 97):
        cand = P[near[anchors[r]]]
        for j in np.flatnonzero(~tun):
            assert np.isclose(cand[:, j], x[r, j]).any()
