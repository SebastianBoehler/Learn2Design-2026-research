"""Evaluated-coordinate Adam state; archives include matching coordinate ages."""
import numpy as np

FIELDS = ('x', 'm', 'v', 'age', 'loss', 'penalty', 'feasible', 'valid')
SECONDS = 14400.


def state(starts):
    x = np.asarray(starts, dtype=np.float64).copy()
    if x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError('state requires a nonempty finite population')
    n = len(x)
    return dict(x=x, m=np.zeros_like(x), v=np.zeros_like(x),
                age=np.zeros(x.shape, dtype=np.int64), loss=np.full(n, np.inf),
                penalty=np.full(n, np.inf), feasible=np.zeros(n, bool),
                valid=np.zeros(n, bool))


def copy(s):
    return {key: value.copy() for key, value in s.items()}


def snapshot(**states):
    return {f'{name}_{key}': value.copy() for name, s in states.items()
            for key, value in s.items()}


def assign(target, source, indices, source_indices=None):
    source_indices = indices if source_indices is None else source_indices
    for key in FIELDS:
        target[key][indices] = source[key][source_indices].copy()


def observe(s, result):
    n = len(s['x'])
    values = {key: np.asarray(getattr(result, key), dtype=bool if key == 'feasible' else float)
              for key in ('loss', 'penalty', 'feasible')}
    if any(value.shape != (n,) for value in values.values()):
        raise ValueError('observed population shape differs')
    s.update({key: value.copy() for key, value in values.items()})
    s['valid'] = np.isfinite(s['loss']) & np.isfinite(s['penalty'])


def better(candidate, reference):
    same = candidate['feasible'] == reference['feasible']
    cm = np.where(candidate['feasible'], candidate['loss'], candidate['penalty'])
    rm = np.where(reference['feasible'], reference['loss'], reference['penalty'])
    return candidate['valid'] & (~reference['valid'] |
        (candidate['feasible'] & ~reference['feasible']) | (same & (cm < rm)))


def improve(archive, current):
    selected = np.flatnonzero(better(current, archive))
    assign(archive, current, selected)
    return selected


def reset(s, points, mask=None):
    points = np.asarray(points, dtype=float)
    mask = np.ones_like(s['x'], dtype=bool) if mask is None else np.asarray(mask, bool)
    if points.shape != s['x'].shape or mask.shape != s['x'].shape or not np.isfinite(points).all():
        raise ValueError('invalid coordinate reset')
    s['x'][mask] = points[mask]
    for key in ('m', 'v', 'age'):
        s[key][mask] = 0
    rows = mask.any(axis=1)
    s['valid'][rows] = False
    s['loss'][rows] = s['penalty'][rows] = np.inf
    s['feasible'][rows] = False


def update(s, gradient, seconds, rng):
    """Native-like NumPy update, not a byte-identical JAX native trajectory."""
    g = np.asarray(gradient, dtype=float).copy()
    if g.shape != s['x'].shape or not np.isfinite(g).all():
        raise ValueError('invalid gradient')
    if not np.isfinite(seconds) or not 0 <= seconds < SECONDS:
        raise ValueError('update outside scored clock')
    scale = np.maximum(np.max(np.abs(g), axis=1), 1.)
    scaled = g / scale[:, None]
    norm = np.linalg.norm(scaled, axis=1)
    g = scaled / np.maximum(1. / scale, norm + 1e-12 / scale)[:, None]
    s['age'] += 1
    s['m'] = .9 * s['m'] + .1 * g
    s['v'] = .99 * s['v'] + .01 * g * g
    rate = .2 - .18 * seconds / SECONDS
    mhat = s['m'] / (1. - .9 ** s['age'])
    vhat = s['v'] / (1. - .99 ** s['age'])
    noise = .005 + .045 * max(0., 1. - seconds / 4320.)
    s['x'] += -rate * mhat / (np.sqrt(vhat) + 1e-8) + noise * rng.normal(size=g.shape)
    s['valid'][:] = False
    if not np.isfinite(s['x']).all():
        raise ValueError('nonfinite updated coordinates')
