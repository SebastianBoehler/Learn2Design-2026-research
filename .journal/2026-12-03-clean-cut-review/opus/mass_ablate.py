"""c10 deep design (DX1 row 40): set every mass to its upper bound; loss, feasibility and max hard power before/after."""
import json, sys, numpy as np, jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
sys.path.insert(0, "lab/dx1"); from verify import official_x
rows = [json.loads(l) for l in open(".journal/day-review-20261011/fused2/data/dx1-20261130/designs/d10-pol-s-best.jsonl")]
r = min(rows, key=lambda r: r["best"]); p = UIFOProblem(size=3, topology_seed=int(r["topology_seed"]))
lb, ub = map(np.asarray, p.bounds); x0 = official_x(r["best_bounded"], lb, ub)
keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]; mi = [i for i, k in enumerate(keys) if k.endswith("|mass")]
def ev(x):
    l, a = p.objective_function_aux(x); return float(a["sensitivity_loss"]), bool(a["is_feasible"]), float(np.max(np.asarray(a["power_values"]["hard"])))
x = x0.copy(); x[mi] = ub[mi]
print("light masses (<0.1 kg):", int((x0[mi] < 0.1).sum()), "of", len(mi)); print("base", ev(x0)); print("all masses max", ev(x))
