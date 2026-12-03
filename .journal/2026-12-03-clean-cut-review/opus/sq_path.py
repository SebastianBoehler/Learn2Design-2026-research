"""Where does the squeezed vacuum go in a UIFO? Raw quantum-noise ASD at the readout with squeezers 0 vs 10 dB
(anti-squeezing angle scan), on the c10 design and with each squeezer's boundary mirror forced transparent."""
import json, sys, numpy as np, jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
from differometor.simulate import simulate
sys.path.insert(0, "lab/dx1"); from verify import official_x
rows = [json.loads(l) for l in open(".journal/day-review-20261011/fused2/data/dx1-20261130/designs/d10-pol-s-best.jsonl")]
r = min(rows, key=lambda r: r["best"])
p = UIFOProblem(size=3, topology_seed=int(r["topology_seed"]))
lb, ub = np.asarray(p.bounds); x0 = official_x(r["best_bounded"], lb, ub)
keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]
db = [i for i, k in enumerate(keys) if k.endswith("|db")]; ang = [i for i, k in enumerate(keys) if k.endswith("|angle")]
def qn(x):
    c, s, n = simulate(**{**p._q_arrays, "optimized_parameters": jax.numpy.asarray(x)})[:3]
    return np.abs(np.asarray(n)).ravel()
base = qn(x0)
for i, ia in zip(db, ang):
    sq = keys[i].split("|")[0]; m = "m" + sq.replace("boundary", "")
    refl = [j for j, k in enumerate(keys) if k == f"{m}|reflectivity"]
    for label, xx in (("as-is", x0.copy()),) + ((("mirror R=0", x0.copy()),) if refl else ()):
        if label != "as-is": xx[refl] = 0.0
        b = qn(xx); rat = []
        for a in np.linspace(-90, 90, 13):
            y = xx.copy(); y[i] = 10.0; y[ia] = a; rat.append(np.max(np.abs(qn(y) / b - 1)))
        print(sq, label, "mirror", m, "R idx", refl, "max rel change in q-noise ASD over 13 angles:", f"{max(rat):.2e}")
print("structure: centers/boundaries", p.centers if hasattr(p, 'centers') else '', p.boundaries)
