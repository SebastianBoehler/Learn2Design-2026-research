"""Sparse, charged capture of already returned physical diagnostics."""
import hashlib
import time
import numpy as np
from lab.public_reference.screen_audit import retain

GROUPS = ('hard', 'soft', 'detector')


class Capture:
    def __init__(self, directory, row):
        self.directory = directory
        self.record = row['aux_capture'] = dict(version=2, cadence=100, calls=0,
            records=[], best_feasible=None, simulator_evaluations_added=0,
            host_capture_ns=0, gradient_wrapper_ns=0)

    def observe(self, objective, x, loss, grad, aux):
        started = time.perf_counter_ns()
        try:
            self._observe(objective, x, loss, grad, aux)
        finally:
            self.record['host_capture_ns'] += time.perf_counter_ns() - started

    def _observe(self, objective, x, loss, grad, aux):
        current = self.record
        current['calls'] += 1
        losses = np.asarray(loss, dtype=np.float64).reshape(-1)
        feasible = np.asarray(aux['is_feasible'], dtype=bool).reshape(-1)
        good = losses[feasible & np.isfinite(losses)]
        improved = len(good) > 0 and (
            current['best_feasible'] is None or float(good.min()) < current['best_feasible'])
        if improved:
            current['best_feasible'] = float(good.min())
        if not (current['calls'] == 1 or current['calls'] % 100 == 0 or improved):
            return
        threshold = objective.power_thresholds
        if threshold is None or set(threshold) != set(GROUPS):
            raise ValueError('physical threshold interface differs')
        count = len(losses)
        arrays = dict(x=np.asarray(x), loss=losses, grad=np.asarray(grad),
            feasible=feasible, penalty=np.asarray(aux['penalty']),
            sensitivity_loss=np.asarray(aux['sensitivity_loss']),
            eval_count=np.asarray(objective.eval_count),
            seconds=np.asarray(objective.time_elapsed))
        for group in GROUPS:
            powers = np.asarray(aux['power_values'][group], dtype=np.float64)
            if len(powers) != count:
                raise ValueError('power batch differs from evaluated points')
            arrays['power_' + group] = powers
            arrays['headroom_' + group] = 1. - powers / float(threshold[group])
        arrays['thresholds'] = np.asarray([threshold[group] for group in GROUPS])
        name = f'aux-{len(current["records"]):05d}.npz'
        receipt = retain(self.directory / name, arrays)
        current['records'].append(dict(call=current['calls'], improved=bool(improved), **receipt))


def verify(row, directory):
    record = row['aux_capture']
    if (record['version'] != 2 or record['cadence'] != 100 or
            record['simulator_evaluations_added'] != 0 or not record['records'] or
            record['calls'] < len(record['records']) or
            not isinstance(record['host_capture_ns'], int) or record['host_capture_ns'] <= 0 or
            not isinstance(record['gradient_wrapper_ns'], int) or record['gradient_wrapper_ns'] <= 0):
        raise ValueError('auxiliary capture incomplete')
    previous = 0
    for item in record['records']:
        if item['call'] <= previous or not (item['call'] == 1 or
                item['call'] % 100 == 0 or item['improved']):
            raise ValueError('auxiliary capture selection differs')
        previous = item['call']
        path = directory / item['file']
        if (path.name != item['file'] or
                hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']):
            raise ValueError('auxiliary capture hash differs')
        with np.load(path, allow_pickle=False) as data:
            expected = {'x', 'loss', 'grad', 'feasible', 'penalty', 'sensitivity_loss',
                        'eval_count', 'seconds', 'thresholds'} | {
                prefix + group for prefix in ('power_', 'headroom_') for group in GROUPS}
            if set(data.files) != expected or data['x'].shape != data['grad'].shape:
                raise ValueError('auxiliary capture schema differs')
            for i, group in enumerate(GROUPS):
                np.testing.assert_allclose(data['headroom_' + group],
                    1. - data['power_' + group] / data['thresholds'][i], rtol=0, atol=0)
    return dict(valid=True, records=len(record['records']), calls=record['calls'])
