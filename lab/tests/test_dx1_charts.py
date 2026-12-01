"""DX1 charts and verification mapping (lab/dx1/charts.py, lab/dx1/verify.py)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dx1"))
from charts import Chart  # noqa: E402
from verify import official_x  # noqa: E402

PAIRS = [("m1", "reflectivity"), ("m1", "tuning"), ("m1", "mass"), ("s1", "length"), ("l1", "power"), ("q", "db"),
         ("q", "angle")]
LB = np.array([0, -360, 0.01, 0.1, 0, 0, -360], float)
UB = np.array([1, 360, 200, 4000, 200, 10, 360], float)


@pytest.mark.parametrize("name", ["box", "sig", "lbox"])
def test_roundtrip_and_bounds(name):
    c = Chart(name, PAIRS, LB, UB)
    rng = np.random.default_rng(0)
    for mode in ("uniform", "bimodal", "xuniform"):
        y = c.sample(rng, 64, mode)
        x = c.to_x(y)
        assert np.all(x >= LB - 1e-9) and np.all(x <= UB + 1e-9)
        x2 = c.to_x(c.from_x(x))
        keep = np.ones(len(LB), bool)
        keep[4] = False  # power below 2e-8 W maps to the floor
        assert np.allclose(x2[:, keep], x[:, keep], rtol=1e-7, atol=1e-6)


def test_box_projection_wraps_and_clips():
    c = Chart("box", PAIRS, LB, UB)
    y = np.array([[1.3, 1.25, -0.2, 0.5, 2.0, 0.5, -0.25]])
    p = c.project(y)
    assert p[0, 0] == 1.0 and p[0, 2] == 0.0 and p[0, 4] == 1.0
    assert np.isclose(p[0, 1], 0.25) and np.isclose(p[0, 6], 0.75)
    assert np.allclose(c.to_x(p)[0, [1, 6]], c.to_x(y)[0, [1, 6]])  # wrapping keeps the periodic value


def test_box_log_scale():
    c = Chart("box", PAIRS, LB, UB)
    x = c.to_x(np.array([[0.5] * 7]))[0]
    assert np.isclose(x[2], np.sqrt(0.01 * 200)) and np.isclose(x[3], np.sqrt(0.1 * 4000))
    assert np.isclose(x[4], 200 * 10 ** -5)


def test_official_x_is_reachable_and_close():
    x = np.array([1.0, 359.99, 200.0, 4000.0, 0.0, 10.0, -360.0])
    xo = official_x(x, LB, UB)
    assert np.all(xo > LB - 1e-12) and np.all(xo < UB + 1e-12)
    assert np.max(np.abs(xo - x)) < 1e-9 * (UB - LB).max()


def test_lbox_resolves_high_reflectivity():
    c = Chart("lbox", PAIRS, LB, UB)
    x = np.array([[1 - 1e-9, 0, 1, 1, 1, 0, 0]], float)
    assert abs(c.to_x(c.from_x(x))[0, 0] - (1 - 1e-9)) < 1e-15
    y = c.from_x(x)
    y2 = y.copy(); y2[0, 0] += 0.005  # one LR-sized step moves 1 - R by a factor exp(0.36), not to 1
    assert 0 < 1 - c.to_x(y2)[0, 0] < 1e-9


def test_lbox_tuning_sinh_keeps_locks():
    c = Chart("lbox", PAIRS, LB, UB)
    x = np.array([[0.5, 1e-7, 1, 1, 1, 0, 0], [0.5, -179.9999, 1, 1, 1, 0, 0]], float)
    y = c.from_x(x)
    dev = c.to_x(y)[:, 1]  # detuning from the nearest 180-deg multiple (same physics for mirrors)
    assert np.allclose(dev, [1e-7, 1e-4], rtol=1e-9, atol=0)
    y2 = c.project(y + 0.002)
    assert abs(c.to_x(y2)[0, 1] / 1e-7 - 1) < 0.003  # relative step, the lock survives
