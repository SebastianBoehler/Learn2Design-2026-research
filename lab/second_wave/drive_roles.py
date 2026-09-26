"""Physical proposals derived exclusively from public UIFO context and bounds."""
import numpy as np
from scipy.special import expit
from lab.corpus_transfer import role_key


def roles(obj):
    bounds = np.asarray(obj.bounds, dtype=float)
    pairs = [role_key(pair) for pair in obj.optimization_pairs]
    if bounds.shape != (2, len(pairs)) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
        raise ValueError('DRIVE requires finite, nondegenerate public bounds')
    if len(set(pairs)) != len(pairs):
        raise ValueError('duplicate public parameter roles')
    params = obj.problem_spec['params']
    size, topology = int(params['size']), params['topology']
    parts = topology.split('-')
    if len(parts) != 2 or len(parts[0]) != size**2 or len(parts[1]) != 4*size:
        raise ValueError('invalid public topology encoding')
    positions = ([f'0{c}' for c in range(1, size+1)]
        + [p for r in range(1, size+1) for p in (f'{r}0', f'{r}{size+1}')]
        + [f'{size+1}{c}' for c in range(1, size+1)])
    kinds = {'boundary'+p: kind for p, kind in zip(positions, parts[1])}
    power, squeezers = [], {}
    for index, pair in enumerate(pairs):
        properties = {prop for _, prop in pair}
        if len(properties) != 1:
            raise ValueError('mixed-property tied role is unsupported')
        prop = next(iter(properties))
        if prop not in ('power', 'angle', 'db'):
            continue
        names = tuple(name for name, _ in pair)
        required = 'L' if prop == 'power' else 'S'
        if any(kinds.get(name) != required for name in names):
            raise ValueError('power/squeezing role does not match public boundary type')
        if prop == 'power':
            power.append(index)
        else:
            squeezers.setdefault(names, {})[prop] = index
    if any(set(group) != {'db', 'angle'} for group in squeezers.values()):
        raise ValueError('squeezer db and angle ties must match')
    return dict(problem_spec=obj.problem_spec, bounds=bounds.tolist(), pairs=[[list(p) for p in pair] for pair in pairs],
                power=power, squeezers=[dict(components=list(names), **group)
                    for names, group in sorted(squeezers.items())])


def candidates(parent, context, kind, episode):
    """Keep untouched logits exact; physical endpoints use native 1e-12 interior."""
    parent = np.asarray(parent, dtype=float)
    lb, ub = np.asarray(context['bounds'])
    physical = lb+(ub-lb)*expit(parent)
    result = [parent.copy()]
    if kind == 'power':
        indices = context['power']
        proposals = [physical[indices]*factor for factor in (.5, .75, 1., 1.25, 1.5)] if indices else []
    elif kind == 'squeeze':
        groups = context['squeezers']
        if not groups:
            return np.asarray(result)
        group = groups[episode % len(groups)]
        indices = [group['db'], group['angle']]
        d, a = indices
        dbs = np.unique([lb[d], ub[d], physical[d], 0., 5., 10.])
        # One full scalar noise-angle period where the legal interval permits it.
        angles = np.unique([*np.linspace(lb[a], min(ub[a], lb[a]+180), 12, endpoint=False),
                            min(ub[a], lb[a]+180), physical[a]])
        proposals = [np.array([db, angle]) for db in dbs for angle in angles]
    else:
        raise ValueError('unknown DRIVE profile')
    for values in proposals:
        if np.array_equal(values, physical[indices]):
            continue
        if np.any(values < lb[indices]) or np.any(values > ub[indices]):
            continue
        point = parent.copy()
        unit = np.clip((values-lb[indices])/(ub[indices]-lb[indices]), 1e-12, 1-1e-12)
        point[indices] = np.log(unit/(1-unit))
        # Current exact coordinates remain the first candidate and tie winner.
        if not any(np.array_equal(point, previous) for previous in result):
            result.append(point)
    return np.asarray(result)


def winner(loss, feasible):
    eligible = np.asarray(feasible, bool) & np.isfinite(loss)
    scores = np.where(eligible, loss, np.inf)
    index = int(np.argmin(scores))
    return index if index and scores[index] < scores[0] else 0
