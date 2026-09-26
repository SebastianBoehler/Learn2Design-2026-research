"""R's physical routing proposals and exact feasible/headroom admission rule."""
import hashlib
import numpy as np
from scipy.special import expit

TIMES = (1800., 3600., 5400., 7200.)
CAP = 1440.
GROUPS = ('hard', 'soft', 'detector')


def context(obj):
    pairs, affected = [], []
    for i, value in enumerate(obj.optimization_pairs):
        pair = [value] if len(value) == 2 and all(isinstance(x, str) for x in value) else value
        if not pair or any(len(p) != 2 or not all(isinstance(x, str) for x in p) for p in pair):
            raise ValueError('R invalid public role')
        pair = sorted([list(p) for p in pair])
        if len({tuple(p) for p in pair}) != len(pair):
            raise ValueError('R duplicate tied role')
        props = {p[1] for p in pair}
        if len(props) != 1:
            raise ValueError('R mixed-property tied coordinate')
        if props == {'reflectivity'}:
            affected.append(i)
        pairs.append(pair)
    bounds = np.asarray(obj.bounds, dtype=float)
    if bounds.shape != (2, len(pairs)) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
        raise ValueError('R invalid public bounds')
    if len({str(p) for p in pairs}) != len(pairs):
        raise ValueError('R duplicate coordinate')
    thresholds = {k: float(obj.power_thresholds[k]) for k in GROUPS}
    if any(not np.isfinite(v) or v <= 0 for v in thresholds.values()):
        raise ValueError('R invalid public thresholds')
    return dict(pairs=pairs, bounds=bounds.tolist(), reflectivity=affected, thresholds=thresholds)


def proposals(parent, ctx, episode):
    """Stable distance ordering, rotated by eight eligible coordinates per episode."""
    parent = np.asarray(parent, dtype=float)
    distance = np.minimum(expit(parent), 1-expit(parent))
    indices = [i for i in ctx['reflectivity'] if distance[i] > .001]
    indices.sort(key=lambda i: (distance[i], i))
    if indices:
        shift = (8*episode) % len(indices)
        indices = (indices[shift:]+indices[:shift])[:8]
    points = [parent.copy()]
    for i in indices:
        for unit in (1e-4, 1-1e-4):
            point = parent.copy()
            point[i] = np.log(unit/(1-unit))
            points.append(point)
    return np.asarray(points)


def powers(aux, thresholds, count):
    arrays = {k: np.asarray(aux['power_values'][k], dtype=float).reshape(count, -1) for k in GROUPS}
    utilization = np.zeros(count)
    for k, a in arrays.items():
        if a.shape[1]:
            ratio = np.where(np.isfinite(a) & (a >= 0), a/thresholds[k], np.inf)
            utilization = np.maximum(utilization, np.max(ratio, axis=1))
    return arrays, utilization


def choose(points, loss, feasible, utilization, eligible, ctx):
    """First row is a newly scored parent; padding and late calls never win."""
    loss, feasible = np.asarray(loss), np.asarray(feasible, bool)
    valid = feasible & np.isfinite(loss) & np.isfinite(utilization) & np.asarray(eligible, bool)
    if not valid[0]:
        return 0
    valid &= (loss <= loss[0]+.002) & (utilization <= utilization[0]+.01)
    valid[0] = False
    if not valid.any():
        return 0
    units = expit(np.asarray(points)[:, ctx['reflectivity']])
    simple = (np.minimum(units, 1-units) <= .001).sum(axis=1)
    candidates = np.flatnonzero(valid)
    return int(min(candidates, key=lambda i: (-int(simple[i]-simple[0]), float(loss[i]), int(i))))


def retain(directory, name, arrays):
    path = directory/name
    with path.open('xb') as stream:
        np.savez_compressed(stream, **{k: np.asarray(v) for k, v in arrays.items()})
    return dict(file=name, sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def read(directory, record):
    name = record['file']
    if directory.joinpath(name).name != name:
        raise ValueError('R invalid artifact path')
    data = (directory/name).read_bytes()
    if hashlib.sha256(data).hexdigest() != record['sha256']:
        raise ValueError('R artifact hash mismatch')
    with np.load(directory/name, allow_pickle=False) as saved:
        return {k: saved[k] for k in saved.files}
