"""CPU tests for nc_sweep.py start generators (run: pytest -q test_nc_sweep.py)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nc_sweep  # noqa: E402

KEYS = ["'ml11'|'reflectivity'", "'ml11sus'|'mass'", "'center11'|'tuning'", "'m10_ml11'|'length'",
        "'boundary10'|'power'", "'boundary41'|'db'"]
LB = np.array([1e-12, 0.01, -360.0, 0.1, 0.0, 0.0])
UB = np.array([1 - 1e-12, 200.0, 360.0, 4000.0, 200.0, 10.0])


def norm(x):
    return (x - LB) / (UB - LB)


def test_skeleton_uses_class_values_inside_the_margin():
    u = norm(nc_sweep.starts('skeleton', KEYS, LB, UB, 400, np.random.default_rng(0), 0.02))
    for i in (1, 3, 4, 5):
        assert set(np.round(u[:, i], 6)) == {0.02, 0.98}
    assert set(np.round(u[:, 0], 6)) == {0.02, 0.98, round(0.99, 6)}
    assert 0.0 < u[:, 2].min() and u[:, 2].max() < 1.0 and len(set(u[:, 2])) == 400


def test_power_arm_drives_every_laser_and_switches_squeezers_off():
    u = norm(nc_sweep.starts('power', KEYS, LB, UB, 400, np.random.default_rng(1), 0.02))
    assert np.allclose(u[:, 4], 0.98) and np.allclose(u[:, 5], 0.02)
    assert 0.8 < np.mean(u[:, 1] > 0.5) < 0.97 and 0.7 < np.mean(u[:, 3] > 0.5) < 0.9


def test_uniform_arm_is_inside_bounds():
    x = nc_sweep.starts('uniform', KEYS, LB, UB, 100, np.random.default_rng(2), 0.02)
    assert (x >= LB).all() and (x <= UB).all()
