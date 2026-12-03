"""At archived endpoints: gradient (sigmoid z chart, excluding squeezer params) with all squeezers at db=0 vs db=10
(angle per squeezer = best of 4). Relative gradient change measures whether squeezing opens any local descent signal."""
import json, sys, numpy as np, jax, jax.numpy as jnp; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
for f in sys.argv[1:]:
    r = json.load(open(f)); x0 = np.asarray(r["best_bounded"], float)
    p = UIFOProblem(size=3, topology_seed=int(r["topology_seed"])); keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]
    lb, ub = map(np.asarray, p.bounds)
    u = np.clip((x0 - lb) / (ub - lb), 1e-12, 1 - 1e-12); z0 = np.log(u) - np.log1p(-u)
    L = lambda z: p.objective_function_aux(jnp.asarray(lb) + (jnp.asarray(ub) - jnp.asarray(lb)) * jax.nn.sigmoid(z))[1]["sensitivity_loss"]
    vg = jax.jit(jax.value_and_grad(L))
    sq = [i for i, k in enumerate(keys) if k.endswith("|db") or k.endswith("|angle")]
    keep = np.ones(len(keys), bool); keep[sq] = False
    db = [i for i, k in enumerate(keys) if k.endswith("|db")]
    def zset(z, i, val): z = z.copy(); z[i] = np.log((val - lb[i]) / (ub[i] - val)); return z
    z_a = z0.copy()
    for i in db: z_a = zset(z_a, i, 1e-9 + lb[i])
    v0, g0 = vg(z_a)
    z_b = z0.copy()
    for i in db:
        ia = i + 1 if keys[i + 1].endswith("|angle") else None
        cands = []
        for a in (-60, 0, 45, 90):
            zz = zset(z_b, i, 10 - 1e-9)
            if ia is not None: zz = zset(zz, ia, a)
            cands.append((float(vg(zz)[0]), zz))
        z_b = min(cands, key=lambda t: t[0])[1]
    v1, g1 = vg(z_b)
    g0, g1 = np.asarray(g0)[keep], np.asarray(g1)[keep]
    print(f.split("raw/")[-1].split("/result")[0], f"loss db0 {float(v0):+.5f} db10 {float(v1):+.5f} |g| {np.linalg.norm(g0):.3e} rel dgrad {np.linalg.norm(g1 - g0) / (np.linalg.norm(g0) + 1e-30):.2e}", flush=True)
