"""Fixed synthetic arithmetic probe; never calls Objective or simulator functions."""
import statistics
import time
import jax
import jax.numpy as jnp
import numpy as np
from .state import CorrectionAge


def numerical_probe():
    if not jax.config.jax_enable_x64:
        raise ValueError('correction arithmetic requires float64')
    m, v = jnp.ones((16, 256)), jnp.ones((16, 256))
    def update(age):
        return (m/(1-.9**age))/(jnp.sqrt(v/(1-.99**age))+1e-8)
    maximum_error = 0.
    for step in (1, 2, 13, 100, 1000):
        actual = np.asarray(update(np.full((16, 1), step, np.int64)))
        expected = np.asarray(update(step))
        maximum_error = max(maximum_error, float(np.max(np.abs(actual-expected))))
    if maximum_error > 1e-14:
        raise ValueError('no-reset arithmetic differs beyond frozen tolerance')
    timings = {}
    for corrected in (False, True):
        samples = []
        for _ in range(5):
            age = CorrectionAge(16, corrected)
            update(age.advance(1)).block_until_ready()
            started = time.perf_counter()
            for step in range(2, 102):
                update(age.advance(step)).block_until_ready()
            samples.append((time.perf_counter()-started)/100)
        timings[str(corrected)] = samples
    extra = max(0., statistics.median(timings['True'])-statistics.median(timings['False']))
    if extra > .01:
        raise ValueError('correction bookkeeping exceeds 1% conservative iteration budget')
    return dict(passed=True, objective_evaluations=0, fixed_shape=[16,256],
                maximum_no_reset_error=maximum_error, seconds_per_update=timings,
                extra_seconds=extra, conservative_native_iteration_seconds=1.,
                maximum_fraction=.01, backend=jax.default_backend())
