"""KL1 knowledge-library reader (fused2/kl_sweep.py), Nov 2.

    .venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider lab/tests/test_kl_sweep.py
"""
import json
import sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / '.journal/day-review-20261011/fused2'
sys.path.insert(0, str(F2))

import kl_sweep as K  # noqa: E402

TOPO = 'FDHBBHADF-SSSSSLLSLDLS'  # R3 c2


def test_roles_from_topology_string():
    assert K.role("'boundary10'|'db'", TOPO) == ('db', 'port', 'S')
    assert K.role("'m24'|'reflectivity'", TOPO) == ('reflectivity', 'port-mirror', 'L')
    assert K.role("'m24sus'|'mass'", TOPO) == ('mass', 'port-mirror', 'L')
    assert K.role("'mr23_m24'|'length'", TOPO) == ('length', 'port', 'L')
    assert K.role("'ml11'|'tuning'", TOPO) == ('tuning', 'cell-mirror', 'F', 'l', 'S')
    assert K.role("'mr11'|'tuning'", TOPO) == ('tuning', 'cell-mirror', 'F', 'r', 'cell')
    assert K.role("'center12'|'reflectivity'", TOPO) == ('reflectivity', 'center', 'D')
    assert K.role("['mr11_ml12', 'length']|['mr21_ml22', 'length']", TOPO) == ('length', 'cells', 'D', 'F')


def test_every_target_and_library_key_has_a_role():
    keys = json.load(open(F2 / 'data/nc1-20261031/raw/r3-c2.json'))['arms']['power']['keys']
    assert all(K.role(k, TOPO) is not None for k in keys)
    lib = json.load(open(F2 / 'assets/lib-v4.json'))['entries'][:40]
    assert all(K.role(k, e['topology']) is not None for e in lib for k in e['kv'])


def test_knowledge_excludes_own_orbit_and_starts_respect_arms():
    keys = json.load(open(F2 / 'data/nc1-20261031/raw/r3-c2.json'))['arms']['power']['keys']
    lib = json.load(open(F2 / 'assets/lib-v4.json'))['entries']
    own = {e['topology'] for e in lib} & K.B.own_orbit(TOPO)
    pr, pp, info = K.knowledge(lib, keys, TOPO)
    assert info['roles_found'] == len(keys) and info['donors'] == sum(e['topology'] not in own for e in lib)
    lb, ub = np.zeros(len(keys)), np.ones(len(keys))
    tun = np.array([K.kind(k) == 'tuning' for k in keys])
    lb[tun], ub[tun] = -360.0, 360.0
    for arm in K.ARMS:
        x = K.write_starts(arm, pr, pp, keys, lb, ub, 64, np.random.default_rng(0))
        assert x.shape == (64, len(keys)) and np.all(x >= lb) and np.all(x <= ub)
        resonant = np.allclose(np.abs(x[:, tun]), 360.0 * (1.0 - 2.0 * K.TUNING_SAT))
        assert resonant == (arm != 'roletun')
