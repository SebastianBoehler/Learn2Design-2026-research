"""Fixed-U origin quotas; retain scored merit and the native admission metric."""
import numpy as np

ORIGINS = (-1, 0, 1, 2, 3)  # -1: native screen; 0–3: fixed proposal centers.
START_QUOTAS = (4, 3, 3, 3, 3)
POOL_QUOTAS = (256, 192, 192, 192, 192)
INPUT_COUNTS = (1024, 2048, 2048, 2048, 2048)
SHORTLIST = 64


def _inputs(candidates, merits, origins, bounds):
    x = np.asarray(candidates, dtype=np.float64)
    merit = np.asarray(merits, dtype=np.float64)
    origin = np.asarray(origins)
    limits = np.asarray(bounds, dtype=np.float64)
    if x.ndim != 2 or not x.shape[1] or len(x) != sum(INPUT_COUNTS):
        raise ValueError('stratified U requires the complete 9216-point population')
    if merit.shape != (len(x),) or origin.shape != (len(x),):
        raise ValueError('merit or origin shape differs')
    if not np.issubdtype(origin.dtype, np.integer):
        raise ValueError('origins must be integer provenance labels')
    if tuple(int(np.count_nonzero(origin == value)) for value in ORIGINS) != INPUT_COUNTS:
        raise ValueError('native/island provenance counts differ')
    if not np.isfinite(x).all() or limits.shape != (2, x.shape[1]):
        raise ValueError('invalid candidate coordinates or public bounds')
    if not np.isfinite(limits).all() or np.any(limits[1] <= limits[0]):
        raise ValueError('public bounds must have positive finite widths')
    return x, merit, origin, limits


def _diverse(x, merit, indices, limits, count):
    """Native screen_fp='' metric, deliberately without a coordinate correction.

    Native C contains logit vectors yet divides differences by public physical
    bound widths. Matching that existing metric isolates the origin quota change.
    """
    ordered = indices[np.argsort(merit[indices], kind='stable')][:SHORTLIST]
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        metric = (x[ordered] - limits[0]) / (limits[1] - limits[0])
        distance = np.linalg.norm(metric - metric[0], axis=1)
        chosen = [0]
        while len(chosen) < count:
            distance[chosen] = -np.inf
            picked = int(np.argmax(distance))
            chosen.append(picked)
            distance = np.minimum(distance, np.linalg.norm(metric - metric[picked], axis=1))
    return ordered[chosen]


def select(candidates, merits, origins, bounds):
    """Return immutable-source row indices for 16 starts and a 1024-point reserve.

    No objective calls, score changes or inferred provenance. Finite merit admits
    feasible and infeasible points according to the caller's actual scored merit.
    Exact duplicate vectors have one owner: their first finite input row. Inputs
    should retain the original evaluation order. An origin shortfall raises rather
    than reallocating its quota. Returned indices refer to the unmodified inputs.
    """
    x, merit, origin, limits = _inputs(candidates, merits, origins, bounds)
    finite = np.flatnonzero(np.isfinite(merit))
    _, first = np.unique(x[finite], axis=0, return_index=True)
    unique = np.sort(finite[first])
    starts, reserve = [], []
    for label, count, pool_count in zip(ORIGINS, START_QUOTAS, POOL_QUOTAS, strict=True):
        indices = unique[origin[unique] == label]
        if len(indices) < pool_count:
            raise ValueError(f'origin {label} has fewer than {pool_count} unique finite candidates')
        ordered = indices[np.argsort(merit[indices], kind='stable')]
        reserve.extend(ordered[:pool_count])
        starts.append(_diverse(x, merit, indices, limits, count))
    # Fixed round-robin origins; the fourth native start is the last slot.
    selected = np.array([group[i] for i in range(max(START_QUOTAS))
                         for group in starts if i < len(group)], dtype=np.int64)
    pool = np.array(reserve, dtype=np.int64)
    pool = pool[np.argsort(merit[pool], kind='stable')]
    if not np.isin(selected, pool).all():
        raise ValueError('selected starts are absent from the retained reserve')
    return dict(selected_indices=selected, pool_indices=pool,
                selected_origins=origin[selected].copy(), pool_origins=origin[pool].copy())
