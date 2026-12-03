"""Independent check of gpt 12:18: c9 blind start vector, boundary01 squeezer 10 dB at 4 angles, stock UIFO x64."""
import json, numpy as np, jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
r = json.load(open(".journal/2026-12-02-deeper-search/overnight/blind/result-c9.json"))
x0 = np.asarray(r["start"]["design"], float)
p = UIFOProblem(size=3, topology_seed=int(r["seed"]) if r["seed"] > 1000 else 611496581)
keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]
lb, ub = np.asarray(p.bounds); print(p.topology_string, "in bounds", bool(np.all((x0 >= lb) & (x0 <= ub))))
g = jax.jit(p.objective_function_aux)
def ev(x): l, a = g(x); return float(a["sensitivity_loss"]), bool(a["is_feasible"])
print("start", ev(x0))
i = keys.index("boundary01|db"); ia = keys.index("boundary01|angle"); print("start db/angle", x0[i], x0[ia])
x = x0.copy(); x[i] = 0.0; b0 = ev(x); print("db0", b0)
for a in (0, 45, 90, 135):
    x = x0.copy(); x[i] = 10.0; x[ia] = a; l = ev(x); print("db10 angle", a, l, "delta", round(l[0] - b0[0], 6))
