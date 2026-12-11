"""DLAED4 non-convergence falls back to a bisection root (pilot b150/b151 crashed with INFO=1)."""
import ctypes as ct

import numpy as np
import pytest

from lab.valley import secular


@pytest.fixture
def failing_dlaed4(monkeypatch):
    real = secular._dlaed4()

    def fake(n, index, d, w, delta, rho, value, info):
        real(n, index, d, w, delta, rho, value, info)
        ct.cast(info, ct.POINTER(ct.c_int))[0] = 1  # report non-convergence for every root

    monkeypatch.setattr(secular, "_dlaed4", lambda: fake)
    secular.FALLBACKS.update(dlaed4_bisection=0, dense_eigh=0)


@pytest.mark.parametrize("sigma", [3.0, -0.7, 1e6])
def test_bisection_matches_dense_eigh(failing_dlaed4, sigma):
    rng = np.random.default_rng(7)
    for n in (3, 8, 40):
        poles = np.sort(rng.normal(size=n) * 10 ** rng.uniform(-3, 3, size=n))
        z = rng.normal(size=n)
        values, vectors = secular.rank_one_eigh(poles, z, sigma)
        matrix = np.diag(poles) + sigma * np.outer(z, z)
        assert np.allclose(values, np.linalg.eigvalsh(matrix), rtol=1e-9, atol=1e-9 * np.abs(values).max())
        assert np.abs(vectors.T @ vectors - np.eye(n)).max() < 1e-8
        assert np.abs(matrix @ vectors - vectors * values).max() < 1e-7 * np.abs(values).max()
    assert secular.FALLBACKS["dlaed4_bisection"] > 0


def test_stiff_poles_match_the_converged_path(monkeypatch):
    poles = np.array([1e-12, 1e-3, 1e-3 + 1e-9, 2.0, 1e8, 1e16])
    z = np.array([1e-4, 0.3, 0.2, 1.0, 1e-2, 1e-6])
    ref_values, ref_vectors = secular.rank_one_eigh(poles, z, 5.0)
    real = secular._dlaed4()

    def fake(n, index, d, w, delta, rho, value, info):
        real(n, index, d, w, delta, rho, value, info)
        ct.cast(info, ct.POINTER(ct.c_int))[0] = 1

    monkeypatch.setattr(secular, "_dlaed4", lambda: fake)
    values, vectors = secular.rank_one_eigh(poles, z, 5.0)
    assert np.allclose(values, ref_values, rtol=1e-10, atol=0)
    assert np.abs(np.abs(np.sum(vectors * ref_vectors, axis=0)) - 1).max() < 1e-8
    assert np.abs(vectors.T @ vectors - np.eye(6)).max() < 1e-8
