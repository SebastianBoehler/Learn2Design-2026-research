"""Pure linear algebra for the constrained endpoint analysis and the second-order step.

Problem: minimise s(y) subject to c_k(y) <= 0 (log power ratios). At a point with gradient g, working
set Jacobian J (rows = near-active ports) and constraint values c:

  multipliers(g, J)            least-squares KKT multipliers lam >= 0 of g + J^T lam = 0
  kkt_report(...)              how far the point is from first- and second-order optimality
  constrained_step(...)        argmin  g.p + 1/2 p^T (|H| + mu I) p   s.t.  J p <= -c - margin,
                               with mu chosen by bisection so that |p| <= radius

|H| replaces the eigenvalues of the Lagrangian Hessian by floored magnitudes, as VALLEY does for its
SR1 model. The inequality QP is solved through its dual, a small non-negative least-squares problem.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import nnls

FLOOR = 1e-12


def multipliers(gradient, jacobian):
    """lam >= 0 minimising |g + J^T lam|, and the residual g + J^T lam."""
    if not len(jacobian):
        return np.zeros(0), gradient.copy()
    lam, _ = nnls(jacobian.T, -gradient)
    return lam, gradient + jacobian.T @ lam


def working_set(log_ratio, width):
    """Ports within `width` (in log power) of their limit, or above it."""
    return np.flatnonzero(log_ratio >= -width)


def _dual_step(values, vectors, gradient, jacobian, slack, mu):
    """Solve the QP for one shift mu. values/vectors: eigen-pairs of |H|. slack = -c - margin."""
    inverse = 1. / (values + mu)
    g = vectors.T @ gradient
    if not len(jacobian):
        return -(vectors @ (inverse * g)), np.zeros(0)
    A = jacobian @ vectors  # rows in the eigenbasis
    # With p = -B^{-1}(g + J^T nu) and B^{-1} = V D V^T, the dual of the QP is
    #   min_{nu>=0} 1/2 nu^T (A D A^T) nu + nu^T (A D g + slack).
    nu = _nnqp((A * inverse) @ A.T, A @ (inverse * g) + slack)
    step = -(vectors @ (inverse * (g + A.T @ nu)))
    return step, nu


def _nnqp(P, q):
    """min_{nu>=0} 1/2 nu^T P nu + q^T nu for a small PSD P, by NNLS on a Cholesky factor."""
    n = len(q)
    jitter = 1e-14 * max(1., float(np.trace(P)) / n)
    L = np.linalg.cholesky(P + jitter * np.eye(n))
    # 1/2 |L^T nu + L^{-1} q|^2 = 1/2 nu^T P nu + q^T nu + const
    nu, _ = nnls(L.T, -np.linalg.solve(L, q))
    return nu


def constrained_step(hessian, gradient, jacobian, log_ratio, radius, margin=0.):
    """Saddle-free second-order step inside a Euclidean ball that keeps linearised ports within limits.

    Returns the step, the multipliers of the linearised constraints, the shift and the model decrease."""
    values, vectors = np.linalg.eigh(hessian)
    values = np.maximum(np.abs(values), FLOOR)
    slack = -np.asarray(log_ratio) - margin

    def at(mu):
        return _dual_step(values, vectors, gradient, jacobian, slack, mu)

    step, nu = at(0.)
    mu = 0.
    if np.linalg.norm(step) > radius:
        low, high = 0., max(np.linalg.norm(gradient) / radius, 1e-30)
        while np.linalg.norm(at(high)[0]) > radius and high < 1e300:
            low, high = high, high * 8
        for _ in range(100):
            mid = np.sqrt(low * high) if low > 0 else high / 2 ** 10
            if mid <= low or mid >= high:
                break
            if np.linalg.norm(at(mid)[0]) > radius:
                low = mid
            else:
                high = mid
            if high / max(low, 1e-300) < 1 + 1e-6:
                break
        mu = high
        step, nu = at(mu)
    projected = vectors.T @ step
    decrease = -(gradient @ step + .5 * projected @ (values * projected))
    return step, nu, mu, float(decrease)


def kkt_report(gradient, hessian_lagrangian, jacobian, lam, tolerance=1e-3):
    """First- and second-order optimality of a point of the constrained problem.

    jacobian: rows of the ports treated as active. hessian_lagrangian: Hessian of s + lam . c."""
    residual = gradient + (jacobian.T @ lam if len(jacobian) else 0.)
    if len(jacobian):
        _, sv, vt = np.linalg.svd(jacobian, full_matrices=True)
        rank = int(np.sum(sv > 1e-10 * sv[0]))
        Z = vt[rank:].T
    else:
        rank, Z = 0, np.eye(len(gradient))
    reduced_gradient = Z.T @ gradient
    reduced = Z.T @ hessian_lagrangian @ Z
    values, vectors = np.linalg.eigh(reduced)
    component = vectors.T @ reduced_gradient
    magnitude = np.maximum(np.abs(values), FLOOR)
    full = np.linalg.eigvalsh(hessian_lagrangian)
    return dict(
        gradient_norm=float(np.linalg.norm(gradient)), kkt_residual_norm=float(np.linalg.norm(residual)),
        kkt_residual_relative=float(np.linalg.norm(residual) / max(np.linalg.norm(gradient), 1e-300)),
        reduced_gradient_norm=float(np.linalg.norm(reduced_gradient)), active_rank=rank,
        multipliers=[float(v) for v in lam],
        eig_abs_max=float(np.abs(full).max()), eig_abs_median=float(np.median(np.abs(full))),
        eig_decades={f"1e{e}": int(np.sum(np.abs(full) >= 10. ** e)) for e in (-6, -3, 0, 3, 6, 9)},
        # absolute threshold: the spectrum spans 18 decades, so a relative one hides soft directions
        reduced_negative=int(np.sum(values < -tolerance)),
        reduced_most_negative=float(values.min()),
        # share of the reduced gradient lying along negative-curvature directions of the reduced Hessian
        reduced_gradient_in_negative=float(np.sum(component[values < 0] ** 2) / max(np.sum(component ** 2), 1e-300)),
        # unconstrained-length saddle-free Newton decrease 1/2 sum g_i^2/|lam_i|: an upper-bound style read
        newton_decrement_by_stiffness={f">=1e{e}": float(.5 * np.sum(component[magnitude >= 10. ** e] ** 2
                                                                       / magnitude[magnitude >= 10. ** e]))
                                       for e in (6, 3, 0, -3)})
