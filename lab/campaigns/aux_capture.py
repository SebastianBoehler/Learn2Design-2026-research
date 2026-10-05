"""Sparse, charged capture of already returned physical diagnostics."""
import hashlib
import time
import numpy as np
from lab.public_reference.screen_audit import retain

GROUPS = ('hard', 'soft', 'detector')


def periodic(call, version):
    if version == 2:
        return call % 100 == 0
    # Alternate call parity: fixed cadence otherwise observes only one chunk.
    block, offset = divmod(call, 100)
    return block > 0 and offset == (block + 1) % 2


class Capture:
    def __init__(self, directory, row):
        self.directory = directory
        self.record = row['aux_capture'] = dict(version=3, cadence=100, calls=0,
            cadence_scheme='alternating_block_offset',
            time_semantics='post_call_observation',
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
        is_periodic = periodic(current['calls'], current['version'])
        if not (current['calls'] == 1 or is_periodic or improved):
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
        current['records'].append(dict(call=current['calls'], improved=bool(improved),
            periodic=is_periodic, first=current['calls'] == 1, **receipt))


def verify(row, directory):
    record = row['aux_capture']
    if (record['version'] not in (2, 3) or record['cadence'] != 100 or
            record['simulator_evaluations_added'] != 0 or not record['records'] or
            record['calls'] < len(record['records']) or
            not isinstance(record['host_capture_ns'], int) or record['host_capture_ns'] <= 0 or
            not isinstance(record['gradient_wrapper_ns'], int) or record['gradient_wrapper_ns'] <= 0):
        raise ValueError('auxiliary capture incomplete')
    if record['version'] == 3 and (
            record.get('cadence_scheme') != 'alternating_block_offset' or
            record.get('time_semantics') != 'post_call_observation'):
        raise ValueError('auxiliary capture semantics differ')
    previous = 0
    for item in record['records']:
        is_periodic = periodic(item['call'], record['version'])
        if record['version'] == 3 and (
                item.get('periodic') is not is_periodic or
                item.get('first') is not (item['call'] == 1)):
            raise ValueError('auxiliary capture selection reasons differ')
        if item['call'] <= previous or item['call'] > record['calls'] or not (
                item['call'] == 1 or is_periodic or item['improved']):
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
