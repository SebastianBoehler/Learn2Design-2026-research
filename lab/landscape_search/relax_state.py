"""Evaluated states and acceptance for finite-relaxation basin search."""
import numpy as np

ANCHORS = np.arange(0, 16, 2)
WALKERS = np.arange(1, 16, 2)
TEMPERATURES = np.array([0., 0., 0., 0., .01, .03, .1, .3])
STEPS = 512
FREEZE = 7200.
SIGMA = .4
FIELDS = ('x', 'm', 'v', 'age', 'loss', 'penalty', 'feasible', 'valid')


def state(starts):
    x = np.asarray(starts, dtype=np.float64).copy()
    return dict(x=x, m=np.zeros_like(x), v=np.zeros_like(x),
                age=np.zeros(16, dtype=np.int64), loss=np.full(16, np.inf),
                penalty=np.full(16, np.inf), feasible=np.zeros(16, bool),
                valid=np.zeros(16, bool))


def copy(s):
    return {k: v.copy() for k, v in s.items()}


def assign(dst, src, indices):
    for k in FIELDS:
        dst[k][indices] = src[k][indices]


def observe(s, result):
    s['loss'] = np.asarray(result.loss).copy()
    s['penalty'] = np.asarray(result.penalty).copy()
    s['feasible'] = np.asarray(result.feasible, dtype=bool).copy()
    s['valid'] = np.isfinite(s['loss']) & np.isfinite(s['penalty'])


def improve(archive, candidate):
    better = candidate['valid'] & (~archive['valid'] |
        (candidate['feasible'] & ~archive['feasible']) |
        ((candidate['feasible'] == archive['feasible']) &
         (np.where(candidate['feasible'], candidate['loss'], candidate['penalty']) <
          np.where(archive['feasible'], archive['loss'], archive['penalty']))))
    assign(archive, candidate, np.flatnonzero(better))


def acceptance(parent, trial, uniform):
    p, t, w = parent, trial, WALKERS
    feasible_pair = p['feasible'][w] & t['feasible'][w]
    delta = t['loss'][w] - p['loss'][w]
    probability = np.zeros(8)
    warm = TEMPERATURES > 0
    probability[warm] = np.exp(-np.maximum(delta[warm], 0.) / TEMPERATURES[warm])
    return t['valid'][w] & (~p['valid'][w] |
        (t['feasible'][w] & ~p['feasible'][w]) |
        (feasible_pair & ((delta <= 0.) | (uniform < probability))) |
        (~p['feasible'][w] & ~t['feasible'][w] &
         (t['penalty'][w] < p['penalty'][w])))


def update(s, gradient, elapsed, rng):
    """Native-style anchors, not byte-identical JAX native trajectories."""
    g = np.asarray(gradient, dtype=float).copy()
    if not np.isfinite(g).all():
        raise ValueError('nonfinite RELAX gradient')
    scale = np.maximum(np.max(np.abs(g), axis=1), 1.)
    norm = np.linalg.norm(g / scale[:, None], axis=1)
    g = (g / scale[:, None]) / np.maximum(1. / scale, norm + 1e-12 / scale)[:, None]
    s['age'] += 1
    s['m'] = .9 * s['m'] + .1 * g
    s['v'] = .99 * s['v'] + .01 * g * g
    rate = .2 - .18 * np.clip(elapsed / 14400., 0., 1.)
    s['x'] -= rate * (s['m'] / (1. - .9 ** s['age'][:, None])) / (
        np.sqrt(s['v'] / (1. - .99 ** s['age'][:, None])) + 1e-8)
    noise = .005 + .045 * max(0., 1. - elapsed / 4320.)
    s['x'][ANCHORS] += noise * rng.normal(size=s['x'][ANCHORS].shape)
    s['valid'][:] = False  # Updated points have not yet been evaluated.
    if not np.isfinite(s['x']).all():
        raise ValueError('nonfinite RELAX update')


def snapshot(**states):
    return {f'{name}_{key}': value.copy() for name, s in states.items()
            for key, value in s.items()}
