"""S2fTC (S2fT + two-sided log chart for mirror tunings): chart maths, gradient chain rule, wrap invariance and a full
CPU stand-in run. Built by .journal/day-review-20261011/debate7/build_s2ftc.py."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / 'run_data/day-review-20261011/crlean-s2ftc/package/submission.py'
if not (PKG).exists():  # local, untracked run_data package
    pytest.skip('needs the untracked package under run_data/', allow_module_level=True)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tc = load(PKG, 'crlean_s2ftc')
helpers = load(Path(__file__).with_name('test_crlean_s2.py'), 'crlean_s2_helpers_for_s2ftc')


def tuning_problem():
    """Stand-in problem with the real tuning box (+-360 deg) for every tuning key."""
    topo, pairs, (lb, ub) = helpers.helpers.library_problem()
    lb, ub = np.array(lb, dtype=float), np.array(ub, dtype=float)
    for i, p in enumerate(pairs):
        if p[1] == 'tuning':
            lb[i], ub[i] = -360.0, 360.0
    return topo, pairs, [lb, ub]


def chart_alg(obj):
    alg = tc.LC16Cleanroom()
    alg.obj, alg.rng, alg.notes, alg.best_feasible, alg.cs, alg.vs = obj, np.random.default_rng(0), [], np.inf, 8, 32
    alg.keys = [tc.pair_key(p) for p in obj.optimization_pairs]
    alg.lb, alg.ub = np.asarray(obj.bounds, dtype=np.float64)
    ci = tc.mirror_tuning_index(alg.keys)
    alg.n, alg.ci = len(alg.keys), ci[(alg.lb[ci] <= -90) & (alg.ub[ci] >= 90)]
    return alg


def test_chart_round_trip_is_periodic_and_two_sided():
    x = np.array([360 - 1.7e-5, -360 + 1.7e-5, 180 + 3e-9, -0.25, 89.9, -179.99999, 0.0, 271.0])
    t = tc.chart_to_x(tc.chart_from_x(x))
    want = x - 180.0 * np.round(x / 180.0)
    assert np.all(np.abs(t) <= 90.0) and np.allclose(t, want, rtol=1e-12, atol=1e-13)
    assert t[0] < 0 < t[1]  # both sides of the resonance are representable near the same anchor


def test_mirror_index_selects_tunings_but_not_beamsplitters():
    keys = ["'ml11'|'reflectivity'", "'ml11'|'tuning'", "'center23'|'tuning'", "'b1'|'angle'", "'m13'|'tuning'"]
    assert tc.mirror_tuning_index(keys).tolist() == [1, 4]


def test_gradient_chain_rule_and_wrap_on_stand_in():
    obj = helpers.RecordingSim(*tuning_problem(), max_time=3000.0)
    obj.start_logging()
    alg = chart_alg(obj)
    assert len(alg.ci) > 0
    y = alg._from_x(alg.lb + (alg.ub - alg.lb) * np.random.default_rng(3).uniform(0.05, 0.95, (2, alg.n)))
    loss, _, g = alg._grad_eval(y)
    for i in alg.ci[:5]:
        e = np.zeros_like(y)
        e[:, i] = 1e-6
        fd = (alg._grad_eval(y + e)[0] - alg._grad_eval(y - e)[0]) / 2e-6
        assert np.allclose(fd, g[:, i], rtol=1e-4, atol=1e-9)
    z_before = alg._to_z(y)
    y2 = y.copy()
    y2[:, alg.ci] = tc.chart_from_x(tc.chart_to_x(y[:, alg.ci]) + 180.0)  # same physics one period away
    assert np.allclose(alg._to_z(alg._wrap(y2)), z_before, atol=1e-9)


def test_full_stand_in_run_logs_chart_commit_and_clone():
    obj = helpers.RecordingSim(*tuning_problem(), max_time=3000.0)
    alg = tc.LC16Cleanroom()
    alg.optimize(obj, random_seed=0)
    log = list(alg.phase_log)
    assert 'tuning chart: 0' not in ' '.join(log)
    assert any(l.startswith('tuning chart:') for l in log)
    assert sum(l.startswith('solo') and 'annealing clone' in l for l in log) == 1
    assert log[-1].startswith('done:') and 'rows [' in log[-1]
    assert all(np.isfinite(z).all() for _, z in obj.batches)
