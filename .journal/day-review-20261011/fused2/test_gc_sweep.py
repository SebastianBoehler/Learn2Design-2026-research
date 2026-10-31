"""CPU tests for gc_sweep.py (run: PYTHONPATH=<differometor-fast>/src pytest -q test_gc_sweep.py)."""
import os
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gc_sweep  # noqa: E402
from test_nc_sweep import KEYS, LB, UB, norm  # noqa: E402

A = SimpleNamespace(steps=300, relax_end=200, harden_start=100, lam_max=2.0)


def test_gray_starts_centre_class_coordinates_only():
    u = norm(gc_sweep.gray_starts(KEYS, LB, UB, 2000, np.random.default_rng(0), 0.5))
    for i in (0, 1, 3, 4, 5):
        assert abs(np.median(u[:, i]) - 0.5) < 0.02 and u[:, i].min() > 0.05 and u[:, i].max() < 0.95
    assert u[:, 2].min() < 0.05 and u[:, 2].max() > 0.95  # tuning stays uniform


def test_schedules():
    assert gc_sweep.schedules('relax', 1, A) == (10.0 ** (1 - 1 / 200), 0.0)
    assert gc_sweep.schedules('relax', 200, A) == (1.0, 0.0) and gc_sweep.schedules('grayplain', 1, A) == (1.0, 0.0)
    assert gc_sweep.schedules('gray', 100, A) == (1.0, 0.0) and gc_sweep.schedules('gray', 300, A) == (1.0, 2.0)
    s, lam = gc_sweep.schedules('grayrelax', 150, A)
    assert s > 1.0 and abs(lam - 0.5) < 1e-12


def test_unscheduled_eval_equals_the_true_objective():
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    import s2ft_base as B
    from skeleton_moves import make_grad_eval
    obj = dff.make_fast_objective(837922359, kind='root', max_time=1e9)
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    z = np.random.default_rng(3).normal(0.0, 1.5, (4, len(keys)))
    m0, g0 = make_grad_eval(obj._problem, bounds, 4)(z)
    ev = gc_sweep.make_sched_eval(obj._problem, keys, bounds, 4)
    m1, g1 = ev(z, 1.0, 0.0)
    assert np.allclose(m0, m1) and np.allclose(g0, g1, rtol=1e-6, atol=1e-9)
    m2, g2 = ev(z, 10.0, 1.0)
    assert np.allclose(m0, m2) and not np.allclose(g0, g2)  # schedules change the step, not the recorded merit
