"""Local logit geometry: symmetric checks without physical-bound clipping."""
import numpy as np
from scipy.optimize import linprog

ACTIVE = 4
INITIAL_RADIUS, MIN_RADIUS, MAX_RADIUS = .02, .0003125, .08
DIFFERENCE = 1e-4
MAX_STEPS = 4


def direction(x, utility, derivative, radius):
    x, utility, derivative = map(np.asarray, (x, utility, derivative))
    if (derivative.shape != (ACTIVE+1, len(x)) or utility.shape != (ACTIVE,)
            or not all(np.isfinite(a).all() for a in (x, utility, derivative))
            or np.any(utility > 1) or not MIN_RADIUS <= radius <= MAX_RADIUS):
        raise ValueError('invalid coupled model')
    solved = linprog(derivative[0], A_ub=derivative[1:], b_ub=.8*(1-utility),
                     bounds=[(-radius, radius)]*len(x), method='highs')
    if not solved.success or not np.isfinite(solved.x).all():
        return None
    delta = np.asarray(solved.x)
    return delta if -derivative[0] @ delta > 1e-10 else None


def difference_points(x, delta):
    unit = np.asarray(delta) / np.max(np.abs(delta))
    return np.asarray(x)[None, :] + np.asarray([[-DIFFERENCE], [DIFFERENCE]])*unit


def derivative_check(points, observed, derivative):
    actual = np.asarray(observed[1])-np.asarray(observed[0])
    predicted = np.asarray(derivative) @ (points[1]-points[0])
    return bool(np.isfinite(actual).all() and np.isfinite(predicted).all()
        and np.allclose(actual, predicted, rtol=.05, atol=1e-8)), actual, predicted


def next_radius(radius, feasible, ratio):
    if not feasible or not np.isfinite(ratio) or ratio < .25:
        return max(MIN_RADIUS, radius*.25)
    return min(MAX_RADIUS, radius*1.5) if ratio >= .75 else radius
