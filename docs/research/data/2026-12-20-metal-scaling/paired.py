"""Reproduce the two-scheduler comparison. See the study for the baseline import."""

import json
import sys
from time import perf_counter

import difo
import numpy as np


def measure(seed):
    difo.configure(profile="cold-fused", device="cpu")
    import jax
    from difo.metal import Precise
    from old.metal.precise import Precise as Baseline

    p = difo.make_fast_problem(seed, size=3, n_frequencies=50)
    rng = np.random.default_rng([seed, 20261220])
    x = rng.uniform(*p.bounds, size=(2048, p.n_params))
    solvers = Baseline(p), Precise(p)
    for n in (1, 16, 32, 64, 256, 1024, 2048):
        pairs = []
        repeats = 4 if n >= 256 else max(6, min(52, 240 // n))
        for i in range(repeats + 1):
            start = i * n % (len(x) - n + 1)
            designs = x[start : start + n]
            times = [0.0, 0.0]
            results = []
            for index in (0, 1) if i % 2 else (1, 0):
                solver = solvers[index]
                tick = perf_counter()
                results.append(solver.value_and_grad_aux(designs))
                times[index] = perf_counter() - tick
            for a, b in zip(*map(jax.tree.leaves, results), strict=True):
                np.testing.assert_array_equal(a, b)
            if n >= 32:
                assert solvers[0].dispatches == solvers[1].dispatches
                assert solvers[1].gpu_seconds > 0
            if i:
                pairs.append(times)
        print(json.dumps([seed, n, pairs]), flush=True)


if __name__ == "__main__":
    measure(int(sys.argv[1]))
