"""Actual-backend synthetic overhead gate for the fixed mixed policy."""
import statistics
import time
import jax.numpy as jnp
from .benchmark import numerical_probe as native_probe
from .mixed import MixedCorrectionAge


def numerical_probe():
    report = native_probe()
    m, v = jnp.ones((16, 256)), jnp.ones((16, 256))

    def update(age):
        return (m/(1-.9**age))/(jnp.sqrt(v/(1-.99**age))+1e-8)

    samples = []
    for _ in range(5):
        age = MixedCorrectionAge(16, True)
        update(age.advance(1)).block_until_ready()
        started = time.perf_counter()
        for step in range(2, 102):
            update(age.advance(step)).block_until_ready()
        samples.append((time.perf_counter()-started)/100)
    extra = max(0., statistics.median(samples)-statistics.median(report['seconds_per_update']['False']))
    if extra > .01:
        raise ValueError('mixed correction exceeds frozen overhead gate')
    report['seconds_per_update']['mixed'] = samples
    report['extra_seconds'] = max(report['extra_seconds'], extra)
    report['corrected_slots'] = list(range(0, 16, 2))
    return report
