"""Does injected squeezing move the official UIFO loss? Reference simulator, CPU.
Usage: .venv/bin/python sq_test.py designs.jsonl [row_index]"""
import json, sys
import numpy as np
import jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
sys.path.insert(0, "lab/dx1"); from verify import official_x

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
r = sorted(rows, key=lambda r: r.get("best", 9))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
prob = UIFOProblem(size=3, topology_seed=int(r["topology_seed"]))
lb, ub = np.asarray(prob.bounds)
x0 = official_x(r["best_bounded"], lb, ub)
keys = [f"{p[0]}|{p[-1]}" for p in prob.optimization_pairs]
print("topology", prob.topology_string, "homodyne", prob._homodyne)
f = jax.jit(prob.objective_function_aux)
def ev(x):
    l, a = f(x); return float(a["sensitivity_loss"]), bool(a["is_feasible"])
print("base", ev(x0), "claimed", r.get("best"))
db = [i for i, k in enumerate(keys) if k.endswith("|db")]
ang = [i for i, k in enumerate(keys) if k.endswith("|angle")]
print("squeezers", [(keys[i], round(x0[i], 3)) for i in db], [(keys[i], round(x0[i], 1)) for i in ang])
# all db to 0 and to 10, angle scan per squeezer
for val in (0.0, 10.0):
    x = x0.copy(); x[db] = val; print(f"all db={val}", ev(x))
best = (9, None)
for j, (i, ia) in enumerate(zip(db, ang)):
    out = []
    for a in np.linspace(-180, 180, 25):
        x = x0.copy(); x[i] = 10.0; x[ia] = a; out.append((ev(x)[0], a))
    m = min(out); print(keys[i], "10dB best over 25 angles", m, "spread", max(o[0] for o in out) - m)
# sensitivity curve components with/without squeezing
s0 = np.asarray(prob.calculate_sensitivity(x0)); x = x0.copy(); x[db] = 10.0
s1 = np.asarray(prob.calculate_sensitivity(x)); print("max |dlog10 sens| all-10dB:", float(np.max(np.abs(np.log10(s1) - np.log10(s0)))))
