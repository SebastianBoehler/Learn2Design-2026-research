"""Stock re-score of saved run endpoints (best_bounded) vs the run's reported best."""
import json, sys, numpy as np, jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
for p in sys.argv[1:]:
    r = json.load(open(p)); bb = r["best_bounded"]
    x = np.asarray(bb["x"] if isinstance(bb, dict) else bb, float)
    prob = UIFOProblem(size=3, topology_seed=int(r["topology_seed"]))
    l, a = prob.objective_function_aux(x)
    c = r.get("curve") or []
    print(p.split("raw/")[-1], "reported", r.get("best"), "curve-min", min(v[1] for v in c if v[1] is not None),
          "stock", float(a["sensitivity_loss"]), "feasible", bool(a["is_feasible"]))
