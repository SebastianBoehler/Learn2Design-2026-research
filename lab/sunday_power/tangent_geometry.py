"""A small physical-constraint linear model in normalized bounded coordinates."""
import numpy as np
from scipy.optimize import linprog

GROUPS = ('hard', 'soft', 'detector')
ACTIVE = 4
RADIUS = .002
DIFFERENCE = 1e-5


def direction(unit, utilization, derivative):
    """Minimize sensitivity with four linearized power limits and a box trust region."""
    unit, utilization, derivative = map(np.asarray, (unit, utilization, derivative))
    if (derivative.shape != (1 + ACTIVE, len(unit)) or
            utilization.shape != (ACTIVE,) or
            not all(np.isfinite(x).all() for x in (unit, utilization, derivative))):
        raise ValueError('nonfinite or malformed tangent model')
    if np.any((unit <= 0) | (unit >= 1)) or np.any(utilization > 1):
        raise ValueError('tangent model requires a feasible interior parent')
    bounds = [(max(-RADIUS, 1e-12-u), min(RADIUS, 1-1e-12-u)) for u in unit]
    solved = linprog(derivative[0], A_ub=derivative[1:],
                     b_ub=.8*(1-utilization), bounds=bounds, method='highs')
    if not solved.success or not np.isfinite(solved.x).all():
        return None, 'linear_model_failed'
    delta = np.asarray(solved.x)
    if -derivative[0] @ delta <= 1e-10 or np.max(np.abs(delta)) <= 1e-10:
        return None, 'no_predicted_gain'
    return delta, 'trial'


def difference_points(unit, delta):
    """Symmetric when possible; compare the actual displacement at box boundaries."""
    direction = delta / np.max(np.abs(delta))
    return np.clip(np.asarray(unit)[None, :] +
                   np.asarray([[-DIFFERENCE], [DIFFERENCE]])*direction,
                   1e-12, 1-1e-12)


def derivative_check(points, observed, derivative):
    actual = np.asarray(observed[1])-np.asarray(observed[0])
    predicted = np.asarray(derivative) @ (points[1]-points[0])
    good = (np.isfinite(actual).all() and np.isfinite(predicted).all() and
            np.allclose(actual, predicted, rtol=.05, atol=1e-7))
    return bool(good), actual, predicted
