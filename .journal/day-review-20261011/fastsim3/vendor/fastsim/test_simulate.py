"""Drop-in check: fast_simulate(**arrays) vs differometor simulate(**arrays), raw and
with iterative refinement, per setup (q / ampl / freq).  Usage: python test_simulate.py [SEED]"""
import json, os, sys
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
import differometor.simulate  # noqa: F401
S = sys.modules["differometor.simulate"]
from differometor.utils import sigmoid_bounding
from dfbench.problems.uifo.uifo_problem import UIFOProblem
from fastsim import fast_simulate

ORIG = S.solve


def refined(matrix, rhs):
    a, b = matrix.astype(jnp.complex128), rhs.astype(jnp.complex128)
    x = jnp.linalg.solve(a, b)
    for _ in range(3):
        x = x + jnp.linalg.solve(a, b - a @ x)
    return x


def rel(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return float(np.max(np.abs(a - b)) / np.max(np.abs(b)))


seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1491006541
prob = UIFOProblem(size=3, topology_seed=seed)
rng = np.random.default_rng(seed)
out = {}
for name, arr in (("q", prob._q_arrays), ("ampl", prob._ampl_arrays), ("freq", prob._freq_arrays)):
    ref = jax.jit(lambda x: S.simulate(**{**arr, "optimized_parameters": x}))
    S.solve = refined
    refin = jax.jit(lambda x: S.simulate(**{**arr, "optimized_parameters": x}))
    refin.lower(jnp.zeros(prob.n_params))  # trace while patched
    fast = jax.jit(lambda x: fast_simulate(**{**arr, "optimized_parameters": x}))
    worst = {}
    for _ in range(3):
        x = sigmoid_bounding(jnp.asarray(rng.normal(0, 2, prob.n_params)), prob.bounds)
        S.solve = refined
        r2 = refin(x)
        S.solve = ORIG
        r1, f = ref(x), fast(x)
        for i, part in enumerate(("carrier", "signal", "noise")):
            for tag, r in (("vs_ref", r1), ("vs_refined", r2)):
                k = f"{part}_{tag}"
                worst[k] = max(worst.get(k, 0.0), rel(f[i], r[i]))
            k = f"{part}_ref_vs_refined"
            worst[k] = max(worst.get(k, 0.0), rel(r1[i], r2[i]))
    S.solve = ORIG
    out[name] = worst
    print(name, json.dumps(worst), flush=True)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"results_simulate_{seed}.json"), "w") as fh:
    json.dump(out, fh, indent=1)
