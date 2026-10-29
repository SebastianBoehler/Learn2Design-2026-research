"""Stability study (lab/stability): Nyquist count on scalar models and the differometor K(f) extraction."""
import numpy as np
import pytest

from lab.stability.nyquist import KCache, count


class _Static:
    """K(f) for one mass from a closed-form rational spring K(s) = k0 (1 + d) / ((1 + s/g)^2 + d)."""

    def __init__(self, k0, g, d):
        self.k0, self.g, self.d = k0, g, d

    def __call__(self, f):
        s = 2j * np.pi * np.asarray(f)
        K = self.k0 * (1 + self.d) / ((1 + s / self.g) ** 2 + self.d)
        return K[:, None, None], None


def _roots(m, k0, g, d, fp=1.0, Q=1e4):
    """RHP roots of m (s^2 + wp s/Q + wp^2) ((1+s/g)^2 + d) - k0 (1 + d)  (a quartic)."""
    wp = 2 * np.pi * fp
    a = np.polymul([m, m * wp / Q, m * wp ** 2], [1 / g ** 2, 2 / g, 1 + d])
    a[-1] -= k0 * (1 + d)
    return int(np.sum(np.roots(a).real > 0.01))  # count() ignores growth below SIGMA0 = 0.01/s


@pytest.mark.parametrize("k0,d", [(5e3, 0.25), (-5e3, 0.25), (5e3, 4.0), (-5e3, 4.0), (100.0, 1.0), (0.0, 1.0)])
@pytest.mark.parametrize("m", [40.0, 0.01])
def test_count_matches_polynomial_roots(k0, d, m):
    kc = KCache(_Static(k0, 2 * np.pi * 40, d))
    r = count(kc, [m])
    assert r["unresolved"] == 0
    assert r["Z"] == _roots(m, k0, 2 * np.pi * 40, d)
    assert abs(r["Z_raw"] - r["Z"]) < 0.05  # finite-fmax tail of the (s + a)^-2 normalisation


def test_static_flag_is_negative_rigidity():
    r = count(KCache(_Static(1e4, 2 * np.pi * 40, 1.0)), [1.0])  # anti-restoring >> m wp^2
    assert r["static"] and r["Z"] >= 1


def test_fp_spring_matches_textbook():
    pytest.importorskip("differometor")
    from lab.finesse_check.simple_setups import fp
    from lab.stability.textbook import fp_spring
    from lab.stability.validate import setup_coupling
    f = np.geomspace(0.1, 3e4, 40)
    cp = setup_coupling(fp("space_modulation", tuning=-0.01))
    K = cp(f)[0][:, 1, 1]
    Ka, _ = fp_spring(2j * np.pi * f, 0.986, 1 - 5e-6 - 1e-3, 4000, 10, 2 * np.radians(0.01))
    assert np.max(np.abs(K - Ka)) / np.max(np.abs(Ka)) < 1e-3
    assert count(KCache(cp, keep=[1]), [0.01])["Z"] == 2  # restoring spring, anti-damped pair


def test_sparse_values_equal_dense_build():
    pytest.importorskip("differometor")
    from lab.finesse_check.simple_setups import mich
    from lab.stability.kmatrix import make_signal_matrix, make_sparse_values
    from lab.stability.validate import setup_coupling
    cp = setup_coupling(mich("space_modulation"))
    f = np.array([3.3, 517.0, 2e4])
    M = np.asarray(make_signal_matrix(cp.a, cp.x, cp.c)(f))
    r, c, vals = make_sparse_values(cp.a, cp.x, cp.c)
    S = np.zeros_like(M)
    S[:, r, c] = np.asarray(vals(f))
    assert np.array_equal(S, M)
