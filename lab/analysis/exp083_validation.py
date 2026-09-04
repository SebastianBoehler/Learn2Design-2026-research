"""Validate fetched EXP-083 scientific rows without importing the evaluator."""
import hashlib
import math

import numpy as np


def validate_row(row):
    if row.get('experiment') != 'EXP-083' or row.get('status') != 'success':
        raise ValueError('not a successful EXP-083 row')
    if type(row.get('instrumented')) is not bool or row.get('repeat') not in range(12):
        raise ValueError('row outside frozen matrix')
    expected = {
        'topology_seed': 320, 'optimizer_seed': 75101, 'promotion_authorized': False,
        'base_hash': '7336b798e0c6f3504af1158f6b8c3bfc903362cb0cb9281d7cb94ac005e9b35e',
        'fork_state_fingerprint': 'f0c4dcd485020d38e6d8c7d0e131979f3a24f91758dcfe092d9ade39bbd74479',
        'control_sha256': '97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8',
    }
    if any(row.get(k) != v for k, v in expected.items()):
        raise ValueError('frozen scientific identity mismatch')
    runtime = row['runtime']
    devices = runtime['jax']['devices']
    if (runtime['jax']['default_backend'] != 'gpu' or len(devices) != 1
            or devices[0]['device_kind'] != 'NVIDIA A100-SXM4-80GB'):
        raise ValueError('unexpected accelerator')
    trace = row['trace']
    if not trace or [x['eval_count'] for x in trace] != list(range(1, len(trace) + 1)):
        raise ValueError('invalid evaluation sequence')
    times = [x['elapsed_seconds'] for x in trace]
    if (not all(math.isfinite(t) and t >= 0 for t in times)
            or times != sorted(times) or not math.isfinite(row['scored_seconds'])
            or row['scored_seconds'] < 300 or times[-1] > row['scored_seconds']):
        raise ValueError('invalid scored clock')
    observations = row['observations']
    if len(observations) != (32 if row['instrumented'] else 0):
        raise ValueError('unexpected instrumentation length')
    for index, event in enumerate(observations, 1):
        if event['eval_count'] != index or event['loss'] != trace[index - 1]['loss']:
            raise ValueError('instrumented loss does not match trace')
        for key in ('params', 'grads'):
            array = np.ascontiguousarray(np.asarray(event[key], dtype=np.float64))
            if hashlib.sha256(array.tobytes()).hexdigest() != event[key + '_hash']:
                raise ValueError('instrumented array/hash mismatch')
    if observations and observations[0]['params_hash'] != row['fork_state_fingerprint']:
        raise ValueError('first observed parameters differ from frozen fork')
