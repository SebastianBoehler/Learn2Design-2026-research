"""Lineage-complete archives and noisy Adam for delayed proposal admission."""
import numpy as np

ANCHORS = np.arange(8)
PARENTS = np.arange(8, 12)
TRIALS = np.arange(12, 16)
FIELDS = ('x', 'm', 'v', 'age', 'loss', 'penalty', 'feasible', 'valid',
          'lineage', 'origin', 'birth')


def state(starts, seconds):
    if not np.isfinite(seconds) or seconds < 0:
        raise ValueError('invalid MATURE initial clock')
    x = np.asarray(starts, dtype=float).copy()
    if x.ndim != 2 or x.shape[0] != 16 or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError('MATURE requires sixteen finite starts')
    return dict(x=x, m=np.zeros_like(x), v=np.zeros_like(x), age=np.zeros(16, np.int64),
        loss=np.full(16, np.inf), penalty=np.full(16, np.inf), feasible=np.zeros(16, bool),
        valid=np.zeros(16, bool), lineage=np.arange(16), origin=np.arange(16),
        birth=np.full(16, float(seconds)))


def copy(current):
    return {key: value.copy() for key, value in current.items()}


def snapshot(**states):
    return {f'{name}_{key}': value.copy() for name, current in states.items()
            for key, value in current.items()}


def assign(target, source, dst, src=None):
    src = dst if src is None else src
    for key in FIELDS:
        target[key][dst] = source[key][src].copy()


def observe(current, result):
    for key in ('loss', 'penalty', 'feasible'):
        value = np.asarray(getattr(result, key), dtype=bool if key == 'feasible' else float)
        if value.shape != (16,):
            raise ValueError('MATURE evaluation shape differs')
        current[key] = value.copy()
    current['valid'] = np.isfinite(current['loss']) & np.isfinite(current['penalty'])


def better(candidate, reference):
    return candidate['valid'] & (~reference['valid'] |
        (candidate['feasible'] & ~reference['feasible']) |
        ((candidate['feasible'] == reference['feasible']) &
         (np.where(candidate['feasible'], candidate['loss'], candidate['penalty']) <
          np.where(reference['feasible'], reference['loss'], reference['penalty']))))


def improve(archive, current):
    selected = np.flatnonzero(better(current, archive))
    assign(archive, current, selected)


def ranked(current, slots):
    slots = np.asarray(slots, dtype=int)
    if not current['valid'][slots].all():
        raise ValueError('MATURE admission requires finite evaluated lineages')
    metric = np.where(current['feasible'], current['loss'], current['penalty'])
    return np.asarray(sorted(slots, key=lambda i: (not current['feasible'][i], metric[i], i)))


def clear_scores(current, slots):
    current['loss'][slots] = np.inf
    current['penalty'][slots] = np.inf
    current['feasible'][slots] = False
    current['valid'][slots] = False


def initial_usage(starts, candidates, merits):
    candidates, merits = np.asarray(candidates, float), np.asarray(merits, float)
    if candidates.shape != (1024, starts.shape[1]) or merits.shape != (1024,):
        raise ValueError('MATURE requires complete native screening pool')
    if not np.isfinite(candidates).all() or np.isnan(merits).any():
        raise ValueError('invalid MATURE screening pool')
    return np.asarray([any(np.array_equal(point, start) for start in starts)
                       for point in candidates])


def next_screen(candidates, merits, used):
    order = np.argsort(merits, kind='stable')
    eligible = order[~used[order] & np.isfinite(merits[order])]
    if not len(eligible):
        raise ValueError('no unused finite MATURE screen candidate')
    selected = int(eligible[0])
    used |= np.all(candidates == candidates[selected], axis=1)
    return selected


def newborn(current, slot, point, lineage, origin, seconds):
    if not np.isfinite(point).all():
        raise ValueError('nonfinite MATURE proposal')
    current['x'][slot] = point
    current['m'][slot] = current['v'][slot] = 0.
    current['age'][slot] = 0
    current['lineage'][slot] = lineage
    current['origin'][slot] = origin
    current['birth'][slot] = seconds
    clear_scores(current, [slot])


def mutation(point, rng):
    noise = rng.normal(size=point.shape)
    rms = np.sqrt(np.mean(noise * noise))
    if not np.isfinite(rms) or rms == 0:
        raise ValueError('invalid MATURE mutation direction')
    displacement = .4 * noise / rms
    return point + displacement, displacement


def update(current, gradient, seconds, rng):
    g = np.asarray(gradient, dtype=float).copy()
    if g.shape != current['x'].shape or not np.isfinite(g).all():
        raise ValueError('invalid MATURE gradient')
    if not np.isfinite(seconds) or seconds < 0:
        raise ValueError('invalid MATURE clock')
    scale = np.maximum(np.max(np.abs(g), axis=1), 1.)
    scaled = g / scale[:, None]
    g = scaled / np.maximum(1. / scale, np.linalg.norm(scaled, axis=1))[:, None]
    current['age'] += 1
    current['m'] = .9 * current['m'] + .1 * g
    current['v'] = .99 * current['v'] + .01 * g * g
    rate = .2 - .18 * np.clip(seconds / 14400., 0., 1.)
    mhat = current['m'] / (1. - .9 ** current['age'][:, None])
    vhat = current['v'] / (1. - .99 ** current['age'][:, None])
    noise = .005 + .045 * max(0., 1. - seconds / 4320.)
    current['x'] += -rate * mhat / (np.sqrt(vhat) + 1e-8) + noise * rng.normal(size=g.shape)
    current['valid'][:] = False
    if not np.isfinite(current['x']).all():
        raise ValueError('nonfinite MATURE update')
