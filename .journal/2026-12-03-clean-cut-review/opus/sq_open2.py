"""Loss effect of opening a squeezer port on a retained design: for each squeezer boundary mirror R in a grid,
loss with db=0 vs db=10 at the best of 24 angles (official UIFOProblem, x64 CPU).
Usage: sq_open.py designs.jsonl"""
import json, sys, numpy as np, jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
sys.path.insert(0, "lab/dx1"); from verify import official_x
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
r = min(rows, key=lambda r: r.get("best", 9))
p = UIFOProblem(size=3, topology_seed=int(r["topology_seed"]))
lb, ub = np.asarray(p.bounds); x0 = official_x(r["best_bounded"], lb, ub)
keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]
_g = jax.jit(p.objective_function_aux)
def f(X):
    out = [_g(x) for x in X]
    return np.array([float(o[1]["sensitivity_loss"]) for o in out]), np.array([bool(o[1]["is_feasible"]) for o in out])
db = [i for i, k in enumerate(keys) if k.endswith("|db")]; ang = [i for i, k in enumerate(keys) if k.endswith("|angle")]
l0, f0 = f(x0[None]); print(p.topology_string, "base", float(l0[0]), bool(f0[0]))
angles = np.linspace(-90, 90, 12, endpoint=False)
for i, ia in zip(db, ang):
    sq = keys[i].split("|")[0]; m = "m" + sq.replace("boundary", "")
    ri = [j for j, k in enumerate(keys) if k == f"{m}|reflectivity"]
    if not ri: print(sq, "no boundary mirror reflectivity param"); continue
    ri = ri[0]; print(sq, m, "R0", round(float(x0[ri]), 6))
    for R in (x0[ri], 0.9, 0.5, 1e-6):
        X = np.repeat(x0[None], 13, 0); X[:, ri] = R; X[0, i] = 0.0
        X[1:, i] = 10.0; X[1:, ia] = angles
        L, F = f(X); L = np.asarray(L); F = np.asarray(F)
        j = 1 + int(np.argmin(np.where(F[1:], L[1:], np.inf))) if F[1:].any() else 1 + int(np.argmin(L[1:]))
        print(f"   R={R:.6f}  db0 {L[0]:+.4f} feas {bool(F[0])} | db10 best {L[j]:+.4f} feas {bool(F[j])} angle {angles[j-1]:+.1f} | gain {L[j]-L[0]:+.4f}")
