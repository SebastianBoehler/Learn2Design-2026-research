"""Public-role source-power coordinates and a local measured constraint model."""
import numpy as np
from scipy.optimize import linprog
from scipy.special import expit, logit
from lab.corpus_transfer import role_key

GROUPS = ('hard', 'soft', 'detector')
TIMES = (1800., 3600., 5400., 7200.)
CAP = 1440.
RADIUS = .02
DIFFERENCE = .001


def context(obj):
    bounds = np.asarray(obj.bounds, float)
    pairs = [role_key(pair) for pair in obj.optimization_pairs]
    if bounds.shape != (2, len(pairs)) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
        raise ValueError('power profile requires finite public bounds')
    if len(set(pairs)) != len(pairs):
        raise ValueError('power profile duplicate role')
    power = [i for i, pair in enumerate(pairs) if {prop for _, prop in pair} == {'power'}]
    if not power or len(power) > 8:
        raise ValueError('power profile source-power count differs')
    params = obj.problem_spec['params']
    size, topology = int(params['size']), params['topology']
    parts = topology.split('-')
    if len(parts) != 2 or len(parts[0]) != size**2 or len(parts[1]) != 4*size:
        raise ValueError('power profile topology encoding differs')
    positions = ([f'0{c}' for c in range(1, size+1)]
        + [p for r in range(1, size+1) for p in (f'{r}0', f'{r}{size+1}')]
        + [f'{size+1}{c}' for c in range(1, size+1)])
    kinds = {'boundary'+pos: kind for pos, kind in zip(positions, parts[1])}
    if any(any(kinds.get(name) != 'L' for name, _ in pairs[i]) for i in power):
        raise ValueError('power profile coordinate is not a public laser source')
    thresholds = {group: float(obj.power_thresholds[group]) for group in GROUPS}
    if any(not np.isfinite(value) or value <= 0 for value in thresholds.values()):
        raise ValueError('power profile thresholds differ')
    return dict(bounds=bounds.tolist(), pairs=[[list(p) for p in pair] for pair in pairs],
                power=power, thresholds=thresholds)


def candidates(parent, ctx):
    """Fresh parent and symmetric physical-power unit perturbations."""
    parent = np.asarray(parent, float)
    idx = np.asarray(ctx['power'], int)
    unit = expit(parent[idx])
    points, low, high = [parent.copy()], [], []
    for j, current in enumerate(unit):
        lo, hi = max(1e-12, current-DIFFERENCE), min(1-1e-12, current+DIFFERENCE)
        if lo == hi:
            raise ValueError('power finite difference has zero span')
        low.append(lo); high.append(hi)
        for value in (lo, hi):
            child = parent.copy()
            child[idx[j]] = logit(value)
            points.append(child)
    return np.asarray(points), np.asarray(unit), np.asarray(low), np.asarray(high)


def ratios(aux, ctx, count):
    arrays = []
    for group in GROUPS:
        raw = np.asarray(aux['power_values'][group], float).reshape(count, -1)
        arrays.append(np.where(np.isfinite(raw) & (raw >= 0),
                               raw/ctx['thresholds'][group], np.inf))
    return np.concatenate(arrays, axis=1)


def direction(sensitivity, utilization, unit, low, high):
    """Minimize the local sensitivity plane inside every measured power limit."""
    gradient = np.array([(sensitivity[2*j+2]-sensitivity[2*j+1])/(high[j]-low[j])
                         for j in range(len(unit))])
    jacobian = np.column_stack([(utilization[2*j+2]-utilization[2*j+1])/(high[j]-low[j])
                                for j in range(len(unit))])
    if not np.isfinite(gradient).all() or not np.isfinite(jacobian).all():
        return None, gradient, jacobian, 'nonfinite_model'
    bounds = [(max(-RADIUS, 1e-12-u), min(RADIUS, 1-1e-12-u)) for u in unit]
    result = linprog(gradient, A_ub=jacobian, b_ub=1-utilization[0],
                     bounds=bounds, method='highs')
    if not result.success or not np.isfinite(result.x).all():
        return None, gradient, jacobian, 'linear_model_failed'
    delta = np.asarray(result.x)
    if -gradient@delta <= 1e-7 or np.linalg.norm(delta, ord=np.inf) <= 1e-8:
        return None, gradient, jacobian, 'no_predicted_gain'
    return delta, gradient, jacobian, 'trial'


def move(parent, ctx, unit, delta):
    child = np.asarray(parent, float).copy()
    child[ctx['power']] = logit(np.clip(unit+delta, 1e-12, 1-1e-12))
    return child
