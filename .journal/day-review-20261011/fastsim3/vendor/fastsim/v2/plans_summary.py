"""Static sparse-LU plans of the Schur systems for several topologies (tracing only):
size, fill, complex multiply-adds, levels, root size vs dense LU.
Usage: python plans_summary.py [SEED ...]  -> results_plans.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
import jax, jax.numpy as jnp
from dfbench.problems.uifo.uifo_problem import UIFOProblem
import fastsim2 as F2

out = []
for seed in [int(s) for s in sys.argv[1:]] or [1491006541, 1, 42, 7, 2026]:
    prob = UIFOProblem(size=3, topology_seed=seed)
    for setup in ("q", "ampl"):
        a = getattr(prob, f"_{setup}_arrays")
        for kind in ("sparse", "root"):
            F2._LU_PLANS.clear()
            jax.make_jaxpr(lambda z: F2.setup_state(dict(a), z, kind)["s"])(jnp.zeros(prob.n_params))
            (lp,) = F2._LU_PLANS.values()
            row = dict(seed=seed, setup=setup, kind=kind, n_signal=int(a["signal_matrix"].shape[0]), n_schur=lp.n,
                       nnz_lu=lp.nnz, density_lu=lp.nnz / lp.n**2, levels=lp.n_levels, root=lp.n - lp.n0,
                       cmuladds=lp.flops, dense_cmuladds=lp.n**3 // 3, ratio=lp.n**3 / 3 / lp.flops)
            out.append(row)
            print(json.dumps(row), flush=True)
json.dump(out, open(os.path.join(HERE, "results_plans.json"), "w"), indent=1)
