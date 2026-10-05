"""Reject inadmissible LP candidates with an explicit source-bound receipt."""
import numpy as np
from scipy.optimize import linprog
from lab.final_round_sg.geometry import (
    INITIAL_RADIUS, MIN_RADIUS, MAX_RADIUS, chart, names, next_radius, select, trial)


def solve(u, scales, indices, utilization, derivative, radius):
    """Positive/negative split LP with every power row and exact chart box."""
    u, scales, utilization, derivative = map(np.asarray, (u, scales, utilization, derivative))
    k = len(indices)
    if (not k or derivative.shape != (1+len(utilization), k)
            or not MIN_RADIUS <= radius <= MAX_RADIUS
            or not all(np.isfinite(a).all() for a in (u, scales, utilization, derivative))
            or np.any(utilization < 0) or np.any(utilization > 1)):
        raise ValueError('invalid SG local model')
    eye = np.eye(k)
    upper = np.minimum(radius, (1-1e-12-u[indices])/scales[indices])
    lower = np.maximum(-radius, (1e-12-u[indices])/scales[indices])
    signed = np.r_[derivative[1:], eye, -eye]
    A = np.c_[signed, -signed]
    A = np.r_[A, np.ones((1, 2*k))]
    b = np.r_[.8*(1-utilization), upper, -lower, 4*radius]
    g = derivative[0]
    fitted = linprog(np.r_[g, -g], A_ub=A, b_ub=b,
                     bounds=[(0., radius)]*(2*k), method='highs',
                     options={'primal_feasibility_tolerance':1e-10,
                              'dual_feasibility_tolerance':1e-10})
    receipt = dict(status=int(fitted.status), message=fitted.message,
                   constraints=len(utilization), coordinates=k, radius=float(radius))
    if fitted.status == 2:
        return None, receipt
    if not fitted.success or not np.isfinite(fitted.x).all():
        raise RuntimeError('SG LP solver failed: '+fitted.message)
    delta = fitted.x[:k]-fitted.x[k:]
    prediction = float(-g@delta)
    receipt['predicted_gain'] = prediction
    if prediction <= 0:
        return None, receipt
    # HiGHS feasibility tolerances are wider than the chart's strict interior.
    normalized = u[indices]+scales[indices]*delta
    violations = dict(
        chart_indices=indices[(normalized < 1e-12) | (normalized > 1-1e-12)].tolist(),
        maximum_step_excess=float(np.max(abs(delta))-radius-1e-10),
        total_step_excess=float(abs(delta).sum()-4*radius-1e-10),
        power_row_indices=np.flatnonzero(
            derivative[1:]@delta > .8*(1-utilization)+1e-7).tolist())
    if (violations['chart_indices'] or violations['maximum_step_excess'] > 0
            or violations['total_step_excess'] > 0 or violations['power_row_indices']):
        # A solver candidate is not an admissible physical trial. Preserve its
        # exact numerical evidence and use the declared no-proposal transition.
        receipt.update(reason='unsafe_lp_candidate_rejected', violations=violations,
                       candidate_delta=delta.tolist(), normalized=normalized.tolist())
        return None, receipt
    return delta, receipt
