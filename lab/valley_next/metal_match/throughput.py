"""Warm full gradients at the six batch sizes in the Lux figure."""

import json
import sys
from time import perf_counter

import numpy as np


def measure(seed):
    import difo
    import jax
    from difo.metal import Precise

    p = difo.make_fast_problem(seed, size=3, n_frequencies=50)
    solver = Precise(p)
    rng = np.random.default_rng([seed, 20261220])
    low, high = p.bounds
    x = rng.uniform(low, high, size=(2048, p.n_params))
    for batch in (1, 16, 64, 256, 1024, 2048):

        def call():
            return jax.block_until_ready(solver.value_and_grad_aux(x[:batch]))

        (value, aux), g = call()
        assert g.shape == (batch, p.n_params) and np.isfinite(g).all() and solver.dispatches > 0
        np.testing.assert_allclose(value.ravel(), aux["sensitivity_loss"].ravel() + aux["penalty"].ravel())
        repeats = max(1, 32 // batch)
        times = []
        for _ in range(3):
            start = perf_counter()
            for _ in range(repeats):
                out = call()
            times.append((perf_counter() - start) / repeats)
        np.testing.assert_allclose(g, out[1], rtol=1e-8, atol=1e-8)
        entry = dict(
            seed=seed,
            batch=batch,
            n=p.n_params,
            version=difo.__version__,
            reps=repeats,
            seconds=times,
            rate=batch / np.median(times),
            dispatches=solver.dispatches,
        )
        print(json.dumps(entry), flush=True)


if __name__ == "__main__":
    if not sys.argv[1:]:
        raise SystemExit("Pass one or more integer topology seeds")
    import difo

    difo.configure(profile="cold-fused", device="cpu")
    import jax

    for seed in map(int, sys.argv[1:]):
        measure(seed)
        jax.clear_caches()
