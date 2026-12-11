"""Tests for the start, restart and structure helpers in lab.valley_next.fable."""
from types import SimpleNamespace

import numpy as np

from lab.valley.chart import SCALE
from lab.valley_next.fable import fdc, learned, restart, startprior


def test_soft_basis_is_tangent_and_soft():
    hessian = np.diag([1e6, 1e3, .5, -.2, 1e-3, 0.])
    jacobian = np.zeros((1, 6))
    jacobian[0, 5] = 1.
    basis = restart.soft_basis(hessian, jacobian, 1.)
    assert basis.shape == (6, 3)
    np.testing.assert_allclose(jacobian @ basis, 0., atol=1e-12)
    np.testing.assert_allclose(basis.T @ basis, np.eye(3), atol=1e-12)
    curvature = np.abs(np.einsum("ij,ik,kj->j", basis, hessian, basis))
    assert curvature.max() <= 1.
    assert restart.soft_basis(hessian, np.zeros((0, 6)), 1.).shape == (6, 4)


def test_kicked_starts_have_the_requested_length_and_stay_in_the_basis():
    y = np.arange(6.)
    basis = np.eye(6)[:, :2]
    starts = restart.kicked_starts(y, [0., .1, 3.], seed=1, basis=basis)
    np.testing.assert_allclose(np.linalg.norm(starts - y, axis=1), [0., .1, 3.], atol=1e-12)
    np.testing.assert_allclose((starts - y)[:, 2:], 0., atol=1e-12)
    free = restart.kicked_starts(y, [1.], seed=1)
    assert np.count_nonzero(free - y) == 6


def _chart(n=8):
    pairs = (np.array([0, 1]), np.array([2, 3]), None)
    squeezers = (np.array([4]), np.array([5]), None)
    return SimpleNamespace(low=np.zeros(n), width=np.ones(n), optics=pairs, squeezers=squeezers,
                           inverse=lambda designs: designs * SCALE)


def test_chart_uniform_fills_the_chart_and_keeps_pair_radii_inside_it():
    chart = _chart()
    y = startprior.chart_uniform(chart, 2000, seed=0)
    assert y.shape == (2000, 8)
    scalars = y[:, 6:]
    assert scalars.min() >= 0. and scalars.max() <= SCALE
    assert abs(scalars.mean() - SCALE / 2) < .05 * SCALE
    radius = np.hypot(y[:, [0, 1, 4]], y[:, [2, 3, 5]])
    assert radius.max() <= SCALE
    assert abs(radius.mean() - SCALE / 2) < .05 * SCALE
    assert not np.allclose(y, startprior.chart_uniform(chart, 2000, seed=1))


def test_box_uniform_is_reproducible_and_inside_the_box():
    chart = _chart()
    a = startprior.box_uniform(chart, 16, seed=3)
    np.testing.assert_array_equal(a, startprior.box_uniform(chart, 16, seed=3))
    assert a.min() > 0. and a.max() < SCALE


def test_knn_spearman_finds_spatial_structure_and_ignores_noise():
    rng = np.random.default_rng(0)
    points = rng.normal(size=(200, 3))
    smooth = points[:, 0] + .1 * rng.normal(size=200)
    assert fdc.knn_spearman(points, smooth) > .7
    assert abs(fdc.knn_spearman(points, rng.normal(size=200))) < .25
    d = fdc.pairwise(points)
    np.testing.assert_allclose(d[3, 7], np.linalg.norm(points[3] - points[7]), atol=1e-9)


def test_ranks_are_centred_and_ridge_recovers_weights():
    r = learned.ranks([3., -1., 10., 0.])
    np.testing.assert_allclose(r, [.125, -.375, .375, -.125])
    rng = np.random.default_rng(0)
    X = rng.normal(size=(400, 3))
    w = np.array([1., -2., .5])
    np.testing.assert_allclose(learned.ridge(X, X @ w, 1e-9), w, atol=1e-6)
    assert np.linalg.norm(learned.ridge(X, X @ w, 1e6)) < .01
