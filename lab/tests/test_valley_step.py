import numpy as np
import pytest

from lab.valley.secular import rank_one_eigh
from lab.valley.step import ValleyStep, saddle_free_step


@pytest.mark.parametrize("scale", [1., -1.])
def test_secular_reconstructs_with_repeated_and_deflated_poles(scale):
    rng = np.random.default_rng(42)
    d = np.array([-4., -1., -1., 1e-8, .03, 1., 4., 7.])
    z = rng.normal(size=len(d))
    z[5] = 0.
    expected = np.diag(d) + scale * np.outer(z, z)
    values, vectors = rank_one_eigh(d, z, scale)
    fresh, _ = rank_one_eigh(d, z, scale, method="fresh")
    np.testing.assert_allclose(values, fresh, atol=1e-13)
    np.testing.assert_allclose(vectors @ np.diag(values) @ vectors.T, expected, atol=1e-13)
    np.testing.assert_allclose(vectors.T @ vectors, np.eye(len(d)), atol=1e-13)


def test_relative_deflation_preserves_soft_modes():
    d = np.array([1e-8, 1e-3, 1e15, 2e15])
    z = np.array([1e-5, .01, 0., 1.])
    values, vectors = rank_one_eigh(d, z, 1.)
    reduced = np.diag(d[:2]) + np.outer(z[:2], z[:2])
    np.testing.assert_allclose(values[:2], np.linalg.eigvalsh(reduced), rtol=1e-8)
    np.testing.assert_allclose(vectors.T @ vectors, np.eye(4), atol=1e-13)


def test_bisection_obeys_radius_and_linear_system():
    q, _ = np.linalg.qr(np.random.default_rng(1).normal(size=(3, 3)))
    d, g, radius = np.array([-1000., 0., .004]), np.array([1., -2., 3.]), .02
    p, mu = saddle_free_step(q, d, g, radius)
    assert mu > 0
    assert np.linalg.norm(p) <= radius
    assert np.linalg.norm(p) == pytest.approx(radius, rel=1e-12)
    model = (q * np.maximum(np.abs(d), 1e-12)) @ q.T + np.outer(g, g) / .05
    np.testing.assert_allclose((model + mu * np.eye(3)) @ p, -g, atol=1e-11)


def run(fn, point, n, eig_update="secular"):
    optimizer = ValleyStep(len(point), eig_update)
    loss, grad = fn(point)
    radius = .1
    for _ in range(n):
        proposal = optimizer.propose(grad, radius)
        trial = point + proposal.step
        trial_loss, trial_grad = fn(trial)
        optimizer.observe(grad, trial_grad, trial - point)
        ratio = (loss - trial_loss) / proposal.prediction if proposal.prediction > 0 else -np.inf
        if ratio > 1e-4:
            point, loss, grad = trial, trial_loss, trial_grad
        radius = proposal.radius_after(ratio, radius)
        if np.linalg.norm(grad) < 1e-9:
            break
    return point, loss, optimizer


@pytest.mark.parametrize("method", ["secular", "fresh"])
def test_rotated_ill_conditioned_quadratic(method):
    q, _ = np.linalg.qr(np.random.default_rng(4).normal(size=(4, 4)))
    hessian = (q * [1e-3, .01, .1, 1e3]) @ q.T

    def quadratic(x):
        return .5 * x @ hessian @ x, hessian @ x

    start = q @ np.array([2., 2., 2., .04])
    point, loss, _ = run(quadratic, start, 800, method)
    assert loss < 1e-12
    assert np.linalg.norm(point) < 1e-4


def test_rosenbrock():
    def rosenbrock(x):
        a, b = x
        residual = b - a * a
        return (1 - a) ** 2 + 100 * residual ** 2, np.array(
            [2 * (a - 1) - 400 * a * residual, 200 * residual])

    point, loss, _ = run(rosenbrock, np.array([-1.2, 1.]), 1500)
    assert loss < 1e-12
    np.testing.assert_allclose(point, [1, 1], atol=1e-5)


def test_saddle_moves_along_negative_curvature():
    def saddle(x):
        return .5 * (x[0] ** 2 - x[1] ** 2), x * [1, -1]

    point, loss, optimizer = run(saddle, np.array([0., .02]), 25)
    assert loss < -.25
    assert point[1] > .7
    assert optimizer.eigenvalues.min() < 0


def test_skipped_update_still_applies_forgetting():
    step = ValleyStep(2)
    step.eigenvalues = np.array([-.002, .003])
    grad = np.array([1., 2.])
    step.observe(grad, grad, np.zeros(2))
    np.testing.assert_allclose(step.eigenvalues, .99 * np.array([-.002, .003]) + .01e-3)
