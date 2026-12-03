"""For archived endpoints with an open squeezer port (boundary mirror R<0.9): loss as-is, with that port's db=0,
and with db=10 at the best of 8 angles (stock UIFO x64)."""
import json, sys, glob, numpy as np, jax; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d + "/*/result.json")):
        r = json.load(open(f)); x0 = np.asarray(r["best_bounded"], float)
        p = UIFOProblem(size=3, topology_seed=int(r["topology_seed"])); keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]
        sq = [c for c, b in p.boundaries.items() if b == "squeezer" and f"m{c}|reflectivity" in keys]
        op = [c for c in sq if x0[keys.index(f"m{c}|reflectivity")] < 0.9]
        if not op: continue
        g = jax.jit(p.objective_function_aux)
        def ev(x): l, a = g(x); return round(float(a["sensitivity_loss"]), 5), bool(a["is_feasible"])
        base = ev(x0); out = []
        for c in op:
            i, ia = keys.index(f"boundary{c}|db"), keys.index(f"boundary{c}|angle")
            x = x0.copy(); x[i] = 0.0; z = ev(x)
            best = min((ev(np.where(np.arange(len(x0)) == i, 10.0, np.where(np.arange(len(x0)) == ia, a, x0))) + (a,) for a in np.linspace(-90, 90, 8, endpoint=False)), key=lambda t: t[0] if t[1] else 9)
            out.append(dict(cell=c, db=round(x0[i], 2), as_is=base[0], db0=z[0], db10=best[0], angle=round(best[2], 1), gain_vs_db0=round(best[0] - z[0], 5), current_gain=round(base[0] - z[0], 5)))
        print(f.split("raw/")[-1].split("/result")[0], base, out, flush=True)
