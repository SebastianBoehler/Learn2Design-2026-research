"""CPU tests for init_sweep.py oracle mode and the Adam checkpoint helper (run: pytest -q test_init_sweep.py)."""
import hashlib
import json
import os
import sys
import types

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import init_sweep  # noqa: E402


def write_case(tmp_path, merits, topologies):
    lib = tmp_path / 'lib.json'
    lib.write_text(json.dumps(dict(entries=[dict(topology=t, kv={}, loss=-0.3, i=i) for i, t in enumerate(topologies)])))
    rows = [dict(entry=i, topology=t, curve={'1500': m} if m is not None else {'300': 5.0})
            for i, (t, m) in enumerate(zip(topologies, merits))]
    sweep = tmp_path / 'sweep.json'
    sweep.write_text(json.dumps(dict(topology_seed=1, deep_steps=1500, rows=rows,
                                     library_sha256=hashlib.sha256(lib.read_bytes()).hexdigest())))
    return lib, sweep


def test_oracle_picks_lowest_with_topology_cap(tmp_path):
    topologies = ['A'] * 5 + [f'T{i}' for i in range(20)]
    merits = [-0.9, -0.8, -0.7, -0.6, -0.5] + [0.01 * i for i in range(20)]
    lib, sweep = write_case(tmp_path, merits, topologies)
    out = tmp_path / 'orc.json'
    init_sweep.oracle(types.SimpleNamespace(sweep=str(sweep), library=str(lib), out=str(out)))
    picked = [e['i'] for e in json.loads(out.read_text())['entries']]
    assert picked == [0, 1] + list(range(5, 19))  # cap 2 on 'A', then the next lowest, 16 in all


def test_oracle_skips_rows_without_deep_merit(tmp_path):
    topologies = [f'T{i}' for i in range(20)]
    merits = [None, None] + [0.1 * i for i in range(18)]
    lib, sweep = write_case(tmp_path, merits, topologies)
    out = tmp_path / 'orc.json'
    init_sweep.oracle(types.SimpleNamespace(sweep=str(sweep), library=str(lib), out=str(out)))
    assert [e['i'] for e in json.loads(out.read_text())['entries']] == list(range(2, 18))


def test_oracle_rejects_other_library(tmp_path):
    lib, sweep = write_case(tmp_path, [0.0] * 20, [f'T{i}' for i in range(20)])
    lib.write_text(lib.read_text() + ' ')
    with pytest.raises(SystemExit):
        init_sweep.oracle(types.SimpleNamespace(sweep=str(sweep), library=str(lib), out=str(tmp_path / 'o.json')))


def test_adam_run_checkpoints_are_running_minima():
    def grad_eval(z):  # merit = sum z^2, gradient 2z
        return (z ** 2).sum(axis=1), 2 * z
    z0 = np.array([[1.0, -2.0], [0.5, 0.5]])
    best, best_z, curve = init_sweep.adam_run(z0, grad_eval, 30, {0, 10, 20})
    assert sorted(curve) == [0, 10, 20, 30]
    for a, b in [(0, 10), (10, 20), (20, 30)]:
        assert np.all(curve[b] <= curve[a])
    assert np.allclose(best, (best_z ** 2).sum(axis=1)) and np.all(best < (z0 ** 2).sum(axis=1))
