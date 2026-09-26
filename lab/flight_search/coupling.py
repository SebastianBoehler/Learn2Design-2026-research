"""Reflectivity continuation through public native-logit Objective calls."""
import numpy as np
from scipy.special import expit
from . import state as fs

INTERIOR = 1e-8


def reflectivity_mask(pairs, dimension):
    """Parse individual and tied public pairs; reject ambiguous mixed roles."""
    if len(pairs) != dimension:
        raise ValueError('optimization-pair dimension differs')
    roles = []
    for pair in pairs:
        if not isinstance(pair, (tuple, list)) or not pair:
            raise ValueError('invalid optimization pair')
        members = pair if isinstance(pair[0], (list, tuple)) else [pair]
        if any(not isinstance(p, (tuple, list)) or len(p) != 2 or
               not all(isinstance(v, str) for v in p) for p in members):
            raise ValueError('invalid optimization-pair member')
        properties = {p[1] for p in members}
        if len(properties) != 1:
            raise ValueError('tied optimization pair mixes roles')
        roles.append(properties.pop() == 'reflectivity')
    return np.asarray(roles, dtype=bool)


def interval(seconds):
    if not np.isfinite(seconds) or seconds < 0:
        raise ValueError('invalid scored clock')
    boundary = min(7200, int(seconds // 300) * 300)
    return .1 * (1. - np.clip((boundary - 1800.) / 5400., 0., 1.))


def native_points(internal, mask, a):
    """Return native logits and analytic diagonal d(native)/d(internal)."""
    x = np.asarray(internal, dtype=float)
    if x.ndim != 2 or not np.isfinite(x).all() or not 0 <= a < .5:
        raise ValueError('invalid continuation coordinates')
    out, jacobian = x.copy(), np.ones_like(x)
    if a == 0 or not np.any(mask):
        return out, jacobian
    y = x[:, mask]
    s = expit(y)
    u = a + (1. - 2. * a) * s
    out[:, mask] = np.log(u) - np.log1p(-u)
    jacobian[:, mask] = (1. - 2. * a) * s * expit(-y) / (u * (1. - u))
    return out, jacobian


def initial_coordinates(native, mask, a):
    x = np.asarray(native, dtype=float).copy()
    if a and np.any(mask):
        s = np.clip((expit(x[:, mask]) - a) / (1. - 2. * a),
                    INTERIOR, 1. - INTERIOR)
        x[:, mask] = np.log(s) - np.log1p(-s)
    return x


def widen(current, mask, old_a, new_a):
    """Preserve physical coordinates; clear only affected coordinate memory."""
    if not 0 <= new_a <= old_a < .5:
        raise ValueError('continuation interval must widen')
    if new_a == old_a or not np.any(mask):
        return False
    native, _ = native_points(current['x'], mask, old_a)
    points = native.copy()
    if new_a:
        s = (expit(native[:, mask]) - new_a) / (1. - 2. * new_a)
        if np.any((s <= 0) | (s >= 1)):
            raise ValueError('widened point outside interval interior')
        points[:, mask] = np.log(s) - np.log1p(-s)
    fs.reset(current, points, np.broadcast_to(mask, points.shape))
    return True


def retained(current, archive, mask, a, archive_a, archive_native):
    arrays = fs.snapshot(current=current, archive=archive)
    arrays.update(reflectivity_mask=mask.copy(), current_a=np.asarray(a),
                  archive_a=archive_a.copy(), archive_native=archive_native.copy(),
                  current_native=native_points(current['x'], mask, a)[0])
    return arrays


def run(evaluator, starts, candidates, merits, rng):
    del candidates, merits  # This policy has no candidate replacement.
    starts = np.asarray(starts, dtype=float)
    if starts.ndim != 2 or starts.shape[0] != 16 or not np.isfinite(starts).all():
        raise ValueError('COUPLING requires sixteen finite starts')
    mask = reflectivity_mask(evaluator.obj.optimization_pairs, starts.shape[1])
    bounds = np.asarray(evaluator.obj.bounds, dtype=float)
    if bounds.shape != (2, starts.shape[1]) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
        raise ValueError('invalid public bounds')
    local_started_seconds = float(evaluator.elapsed)
    a = interval(local_started_seconds)
    current = fs.state(initial_coordinates(starts, mask, a))
    archive = fs.copy(current)
    archive_a = np.full(16, a)
    archive_native = native_points(current['x'], mask, a)[0]
    waves = transitions = 0
    def save(name):
        return evaluator.retain(name, retained(current, archive, mask, a,
                                               archive_a, archive_native))
    evaluator.record('coupling_start', a=a, reflectivity_count=int(mask.sum()),
                     interval_seconds=300, local_started_seconds=local_started_seconds,
                     initial=save('coupling-initial'))
    try:
        while not evaluator.exhausted:
            seconds = float(evaluator.elapsed)
            evaluator.record('coupling_poll', update_seconds=seconds)
            next_a = interval(seconds)
            if next_a != a:
                before = native_points(current['x'], mask, a)[0]
                changed = widen(current, mask, a, next_a)
                old_a, a = a, next_a
                transitions += 1
                residual = np.max(np.abs(expit(before) - expit(
                    native_points(current['x'], mask, a)[0])))
                evaluator.record('coupling_transition', old_a=old_a, a=a,
                    update_seconds=seconds, reset_coordinates=int(mask.sum()) if changed else 0,
                    normalized_continuity_error=float(residual),
                    retained=save(f'coupling-transition-{transitions}'))
            native, jacobian = native_points(current['x'], mask, a)
            result = evaluator.evaluate(native, gradients=True)
            update_seconds = float(evaluator.elapsed)
            fs.observe(current, result)
            chosen = fs.improve(archive, current)
            archive_a[chosen] = a
            archive_native[chosen] = native[chosen]
            gradient = np.asarray(result.grad, dtype=float) * jacobian
            old_x = current['x'].copy()
            updated = update_seconds < 14400. and not evaluator.exhausted
            if updated:
                fs.update(current, gradient, update_seconds, rng)
            waves += 1
            after = native_points(current['x'], mask, a)[0]
            columns = expit(native[:, mask])
            evaluator.record('coupling_step', wave=waves, a=a, updated=updated,
                update_seconds=update_seconds,
                internal_step_linf=float(np.max(np.abs(current['x'] - old_x))),
                native_step_linf=float(np.max(np.abs(after - native))),
                gradient_linf=float(np.max(np.abs(gradient))),
                reflectivity_min=float(columns.min()) if columns.size else None,
                reflectivity_max=float(columns.max()) if columns.size else None)
    finally:
        evaluator.record('coupling_finish', waves=waves, transitions=transitions, a=a,
                         retained=save('coupling-final'))


def validate(directory, row):
    from .coupling_replay import validate as replay
    return replay(directory, row)
