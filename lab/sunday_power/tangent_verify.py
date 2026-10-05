"""Validate coupled-branch mechanics from measured arrays, not claimed flags."""
import numpy as np
from scipy.special import expit

from .tangent_geometry import ACTIVE, RADIUS, derivative_check, difference_points


def validate_tangent(record, arrays):
    calls = record['calls']
    trials, differences, model = [], [], None
    for index, call in enumerate(calls):
        prefix = f'call_{index}_'
        point, loss, utility, sensitivity, feasible = (
            arrays[prefix+name] for name in ('x', 'loss', 'utilization', 'sensitivity', 'feasible'))
        finite = (np.isfinite(point).all() and np.isfinite(loss).all() and
                  np.isfinite(utility).all() and np.all(utility >= 0) and
                  np.isfinite(sensitivity).all())
        if bool(call['finite']) != bool(finite) or bool(call['feasible']) != bool(feasible):
            raise ValueError('tangent measurement flags differ from raw')
        if call['started'] > call['finished'] or (call['admitted'] and (
                call['seconds'] is None or not call['started'] <= call['seconds'] <= call['finished'])):
            raise ValueError('tangent measured call clock differs')
        if call['kind'] == 'derivative':
            model = index
        elif call['kind'] == 'finite_difference':
            differences.append(index)
        elif call['kind'] == 'trial':
            trials.append(index)
    finite_trial = any(calls[i]['finite'] and calls[i]['admitted'] for i in trials)
    if bool(record['finite_trial']) != finite_trial:
        raise ValueError('tangent trial readiness differs from raw')
    if record['derivative_sanity']:
        if model is None or len(differences) != 2:
            raise ValueError('tangent sanity lacks measured derivative or differences')
        derivative, active, delta = (arrays[k] for k in ('derivative', 'active', 'delta'))
        unit = np.clip(expit(arrays['parent_x']), 1e-12, 1-1e-12)
        base = arrays['call_0_utilization']
        expected_active = np.argsort(-base, kind='stable')[:ACTIVE]
        expected_active = np.pad(expected_active, (0, ACTIVE-len(expected_active)), mode='edge')
        np.testing.assert_array_equal(active, expected_active)
        if (derivative.shape != (ACTIVE+1, len(unit)) or not np.isfinite(derivative).all()
                or not np.isfinite(delta).all() or np.max(np.abs(delta)) > RADIUS+1e-12
                or -derivative[0]@delta <= 1e-10):
            raise ValueError('tangent model or trust direction differs')
        points = difference_points(unit, delta)
        np.testing.assert_array_equal(arrays['difference_points'], points)
        observed = []
        for index, point in zip(differences, points, strict=True):
            np.testing.assert_allclose(expit(arrays[f'call_{index}_x']), point, rtol=1e-12, atol=1e-15)
            observed.append(np.r_[arrays[f'call_{index}_sensitivity'],
                                  arrays[f'call_{index}_utilization'][active]])
        good, actual, predicted = derivative_check(points, observed, derivative)
        np.testing.assert_array_equal(arrays['difference_actual'], actual)
        np.testing.assert_allclose(arrays['difference_predicted'], predicted, rtol=1e-12, atol=1e-14)
        if not good:
            raise ValueError('tangent derivative sanity fails in raw')
    if record['ready'] and not (record['derivative_sanity'] and finite_trial and
                                 record['cap_overrun_seconds'] == 0):
        raise ValueError('tangent ready without bounded measured mechanics')
    if record['accepted']:
        if not trials:
            raise ValueError('accepted tangent child has no measured trial')
        index = trials[-1]
        prefix = f'call_{index}_'
        if (not calls[index]['admitted'] or not calls[index]['finite'] or
                not bool(arrays[prefix+'feasible']) or
                np.any(arrays[prefix+'utilization'] > 1) or
                arrays[prefix+'loss'] >= min(arrays['call_0_loss'], arrays['parent_loss'])-1e-10):
            raise ValueError('accepted tangent child lacks actual feasible improvement')
        expected = np.clip(expit(arrays['parent_x']), 1e-12, 1-1e-12) + record['factor']*arrays['delta']
        np.testing.assert_allclose(expit(arrays[prefix+'x']), expected, rtol=1e-12, atol=1e-15)
    return dict(valid=True, calls=len(calls), trials=len(trials))
