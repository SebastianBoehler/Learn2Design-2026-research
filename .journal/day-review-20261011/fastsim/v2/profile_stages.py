"""Stage timing of v2 (and v1) value at batch 1: setup (entries + Schur values),
factorisation, full value.  Interleaved reps.  Usage: python profile_stages.py [SEED]"""
import json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
from differometor.utils import sigmoid_bounding
from dfbench.problems.uifo.uifo_problem import UIFOProblem
import fastsim as F1, fastsim2 as F2
from objective2 import fast_objective, fast_objective_v2

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1491006541
prob = UIFOProblem(size=3, topology_seed=seed)
qa, aa = dict(prob._q_arrays), dict(prob._ampl_arrays)
B = prob.bounds

def setup(z):
    x = sigmoid_bounding(z, B)
    return [F1.setup_state(a, x)["s"] for a in (qa, aa)]

def fac1(z):
    x = sigmoid_bounding(z, B)
    return [F1.factor(F1.setup_state(a, x)) for a in (qa, aa)]

def fac2(z):
    x = sigmoid_bounding(z, B)
    return [F2.factor(F2.setup_state(a, x)) for a in (qa, aa)]

fns = dict(setup=setup, factor_v1=fac1, factor_v2=fac2, value_v1=fast_objective(prob, True), value_v2=fast_objective_v2(prob, True))
z = jnp.asarray(np.random.default_rng(0).normal(0, 2, prob.n_params))
comp, info = {}, {}
for k, f in fns.items():
    t = time.perf_counter(); c = jax.jit(f).lower(z).compile()
    ca = c.cost_analysis(); ca = ca[0] if isinstance(ca, (list, tuple)) else ca
    info[k] = dict(compile_s=time.perf_counter() - t, flops=float(ca.get("flops", 0)),
                   temp_MB=c.memory_analysis().temp_size_in_bytes / 1e6)
    comp[k] = c; jax.block_until_ready(c(z))
ts = {k: [] for k in comp}
for _ in range(9):
    for k, c in comp.items():
        t = time.perf_counter(); jax.block_until_ready(c(z)); ts[k].append(time.perf_counter() - t)
for k in comp:
    info[k].update(median_ms=1e3 * statistics.median(ts[k]), min_ms=1e3 * min(ts[k]))
    print(k, json.dumps(info[k]), flush=True)
with open(os.path.join(HERE, f"results_profile_{seed}.json"), "w") as fh:
    json.dump(dict(seed=seed, load=os.getloadavg(), stages=info), fh, indent=1)
