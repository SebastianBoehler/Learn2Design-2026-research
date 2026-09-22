"""Persistent lineage state for hot/cold gradient search; not an MCMC sampler."""
import numpy as np

CHAINS = 16
INTERVAL = 128
ROLES = np.repeat([0., .25, 1., 2.], 4)
FIELDS = ('x', 'v', 'age', 'lineage', 'loss', 'grad', 'penalty', 'feasible')


def state(starts):
    x = np.asarray(starts, dtype=np.float64).copy()
    if x.ndim != 2 or x.shape[0] != CHAINS or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError('EXCHANGE requires sixteen finite starts')
    return dict(x=x, v=np.zeros_like(x), age=np.zeros(CHAINS, dtype=np.int64),
                lineage=np.arange(CHAINS), loss=np.full(CHAINS, np.inf),
                grad=np.zeros_like(x), penalty=np.full(CHAINS, np.inf),
                feasible=np.zeros(CHAINS, dtype=bool))


def copy(current):
    return {key: value.copy() for key, value in current.items()}


def snapshot(**states):
    return {f'{name}_{key}': value.copy() for name, current in states.items()
            for key, value in current.items()}


def observe(current, result):
    for key in ('loss', 'grad', 'penalty', 'feasible'):
        value = np.asarray(getattr(result, key), dtype=bool if key == 'feasible' else float)
        if value.shape != current[key].shape:
            raise ValueError('EXCHANGE evaluation shape differs')
        current[key] = value.copy()
    if not np.isfinite(current['grad']).all():
        raise ValueError('nonfinite EXCHANGE gradient')


def better(current, source, target):
    """Strict feasibility-first ordering; invalid scores never defeat valid ones."""
    f = current['feasible']
    merit = np.where(f, current['loss'], current['penalty'])
    valid = np.isfinite(merit)
    return valid[source] & (~valid[target] | (f[source] & ~f[target]) |
        ((f[source] == f[target]) & (merit[source] < merit[target])))


def exchange(current, wave):
    if wave <= 0 or wave % INTERVAL:
        raise ValueError('invalid exchange wave')
    group = 1 + (wave // INTERVAL - 1) % 3
    cold = np.arange(4)
    hot = cold + 4 * group
    accepted = better(current, hot, cold)
    before = copy(current)
    for key in FIELDS:
        current[key][cold[accepted]] = before[key][hot[accepted]]
        current[key][hot[accepted]] = before[key][cold[accepted]]
    arrays = snapshot(before=before, after=current)
    arrays.update(cold=cold, hot=hot, accepted=accepted, roles=ROLES.copy())
    return arrays


def update(current, elapsed, rng):
    """One RMSprop drift and role-dependent Gaussian draw, at one recorded clock."""
    if not np.isfinite(elapsed) or elapsed < 0:
        raise ValueError('invalid EXCHANGE update clock')
    g = current['grad'].copy()
    if not np.isfinite(g).all():
        raise ValueError('nonfinite EXCHANGE gradient')
    scale = np.maximum(np.max(np.abs(g), axis=1), 1.)
    scaled = g / scale[:, None]
    norm = np.linalg.norm(scaled, axis=1)
    g = scaled / np.maximum(1. / scale, norm)[:, None]
    current['age'] += 1
    current['v'] = .99 * current['v'] + .01 * g * g
    corrected = current['v'] / (1. - .99 ** current['age'][:, None])
    rate = .05 - .045 * np.clip(elapsed / 14400., 0., 1.)
    drift = rate * g / (np.sqrt(corrected) + 1e-8)
    drift /= np.maximum(1., np.max(np.abs(drift), axis=1) / .5)[:, None]
    # Draw all slots consistently, including zero-noise refiners, for exact replay.
    noise = rng.normal(size=current['x'].shape)
    current['x'] += -drift + rate * ROLES[:, None] * noise
    if not np.isfinite(current['x']).all():
        raise ValueError('nonfinite EXCHANGE coordinates')
