"""Bounded sparse physical chart and a complete local inequality model."""
import numpy as np
from scipy.optimize import linprog

PROPERTIES = frozenset(('reflectivity', 'tuning', 'mass', 'power', 'length', 'db', 'angle'))
INITIAL_RADIUS, MIN_RADIUS, MAX_RADIUS = .00125, .0003125, .005


def names(pairs):
    result = []
    for pair in pairs:
        roles = [pair] if isinstance(pair[0], str) else pair
        props = {p for _, p in roles}
        if len(props) != 1 or not props <= PROPERTIES:
            raise ValueError('SG requires a known, single-property public coordinate')
        result.append(next(iter(props)))
    return result


def chart(x):
    import jax
    import jax.numpy as jnp
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError('SG parent logits must be finite')
    # Match the inherited N forward map on the executing JAX backend.
    u = np.asarray(jax.nn.sigmoid(jnp.asarray(x)))
    return u, np.maximum(u*(1-u), .001)


def select(gradient, scales, properties):
    gradient, scales = np.asarray(gradient), np.asarray(scales)
    if gradient.shape != scales.shape or len(properties) != len(gradient):
        raise ValueError('SG chart/gradient dimensions differ')
    if not np.isfinite(gradient).all():
        raise ValueError('SG nonfinite sensitivity gradient')
    order = np.argsort(-np.abs(gradient*scales), kind='stable')
    counts, chosen = {}, []
    for i in order:
        prop = properties[i]
        if counts.get(prop, 0) == 4:
            continue
        chosen.append(int(i))
        counts[prop] = counts.get(prop, 0)+1
        if len(chosen) == 12:
            break
    return np.asarray(chosen, dtype=np.int32)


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
    if (np.any(normalized < 1e-12) or np.any(normalized > 1-1e-12)
            or np.max(abs(delta)) > radius+1e-10 or abs(delta).sum() > 4*radius+1e-10
            or np.any(derivative[1:]@delta > .8*(1-utilization)+1e-7)):
        raise RuntimeError('SG LP solution violates its declared chart/model bounds')
    return delta, receipt


def trial(x, u, scales, indices, delta):
    result = np.asarray(x).copy()
    moved = u[indices]+scales[indices]*delta
    if not np.isfinite(moved).all() or np.any(moved < 1e-12) or np.any(moved > 1-1e-12):
        raise ValueError('SG trial chart left the physical interior')
    result[indices] = np.log(moved)-np.log1p(-moved)
    return result


def next_radius(radius, feasible, ratio):
    if not feasible or ratio < .25:
        return max(MIN_RADIUS, radius*.25)
    if ratio >= .75:
        return min(MAX_RADIUS, radius*1.5)
    return radius
