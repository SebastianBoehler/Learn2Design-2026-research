"""Reconstruct Q geometry and true feasibility from retained measurements."""
import numpy as np
from .geometry import (ACTIVE, INITIAL_RADIUS, MAX_STEPS, derivative_check,
                       difference_points, next_radius)


def validate_coupled(record, arrays):
    calls = record['calls']
    for i, call in enumerate(calls):
        prefix = f'call_{i}_'
        x, loss, utility, sensitivity, feasible = [arrays[prefix+k] for k in
            ('x', 'loss', 'utilization', 'sensitivity', 'feasible')]
        finite = bool(np.isfinite(x).all() and np.isfinite(loss) and np.isfinite(sensitivity)
                      and np.isfinite(utility).all() and np.all(utility >= 0))
        if call['finite'] != finite or call['feasible'] != bool(feasible):
            raise ValueError('coupled raw flags differ')
        if (call['started'] > call['finished'] or call['admitted'] and
                not call['started'] <= call['seconds'] <= call['finished']):
            raise ValueError('coupled call clock differs')
    if len(record['steps']) > MAX_STEPS:
        raise ValueError('coupled iteration cap differs')
    radius, accepted, ready = INITIAL_RADIUS, False, False
    for i, step in enumerate(record['steps']):
        prefix = f'step_{i}_'
        base = f'call_{step["base"]}_'
        x, utility = arrays[base+'x'], arrays[base+'utilization']
        active = np.argsort(-utility, kind='stable')[:ACTIVE]
        active = np.pad(active, (0, ACTIVE-len(active)), mode='edge')
        np.testing.assert_array_equal(step['active'], active)
        if step['radius'] != radius:
            raise ValueError('adaptive radius differs')
        if not step['derivative_sanity']:
            continue
        derivative, delta = arrays[prefix+'derivative'], arrays[prefix+'delta']
        if derivative.shape != (ACTIVE+1, len(x)) or np.max(np.abs(delta)) > radius+1e-12:
            raise ValueError('coupled model shape or trust radius differs')
        points = difference_points(x, delta)
        np.testing.assert_allclose(arrays[prefix+'difference_points'], points, rtol=2e-15, atol=2e-15)
        observed = []
        for j, point in zip(step['differences'], points, strict=True):
            np.testing.assert_array_equal(arrays[f'call_{j}_x'], arrays[prefix+'difference_points'][len(observed)])
            observed.append(np.r_[arrays[f'call_{j}_sensitivity'], arrays[f'call_{j}_utilization'][active]])
        good, actual, predicted = derivative_check(points, observed, derivative)
        np.testing.assert_array_equal(arrays[prefix+'difference_actual'], actual)
        np.testing.assert_allclose(arrays[prefix+'difference_predicted'], predicted, rtol=1e-10, atol=1e-12)
        if not good:
            raise ValueError('coupled raw derivative check fails')
        if step['trial'] is None:
            continue
        j = step['trial']
        ready |= calls[j]['finite'] and calls[j]['admitted']
        trial = f'call_{j}_'
        np.testing.assert_allclose(arrays[trial+'x'], x+delta, rtol=2e-15, atol=2e-15)
        predicted_gain = float(-derivative[0] @ delta)
        actual_gain = float(arrays[base+'sensitivity']-arrays[trial+'sensitivity'])
        ratio = actual_gain/predicted_gain
        feasible = bool(calls[j]['finite'] and calls[j]['admitted'] and arrays[trial+'feasible']
                        and np.all(arrays[trial+'utilization'] <= 1))
        if step['actual_feasible'] != feasible:
            raise ValueError('coupled actual feasibility differs')
        for key, expected in (('predicted_gain', predicted_gain), ('actual_gain', actual_gain)):
            np.testing.assert_allclose(step[key], expected, rtol=1e-10, atol=1e-12)
        radius = next_radius(radius, feasible, ratio)
        if step['next_radius'] != radius:
            raise ValueError('coupled radius update differs')
        if step['accepted']:
            if not feasible or ratio < .1 or arrays[trial+'loss'] >= arrays[base+'loss']-1e-10:
                raise ValueError('coupled acceptance lacks actual improvement')
            accepted = True
    if record['accepted'] != accepted:
        raise ValueError('coupled acceptance census differs')
    expected_ready = bool(ready and all(s['derivative_sanity'] for s in record['steps'] if s.get('differences'))
                          and record['cap_overrun_seconds'] == 0)
    if record['ready'] != expected_ready:
        raise ValueError('coupled mechanics claim differs')
