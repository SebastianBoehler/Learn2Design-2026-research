"""CPU pre-qualification: does local Adam from the c9 coupled-route template keep the squeezer coupling?
Arms: boundary01 db pinned at 10 dB (angle free) vs pinned at 0 dB. Stock objective (with penalty), sigmoid chart,
Adam lr 0.02, N steps. Reports best feasible loss and the anti-squeeze response (loss(angle+90) - loss(angle)) at end."""
import json, sys, numpy as np, jax, jax.numpy as jnp; jax.config.update("jax_enable_x64", True)
from dfbench.problems.uifo.uifo_problem import UIFOProblem
N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
LR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.002
r = json.load(open(".journal/2026-12-02-deeper-search/overnight/blind/result-c9.json"))
x0 = np.asarray(r["start"]["design"], float)
p = UIFOProblem(size=3, topology_seed=611496581); keys = [f"{q[0]}|{q[-1]}" for q in p.optimization_pairs]
lb, ub = map(np.asarray, p.bounds); LB, UB = jnp.asarray(lb), jnp.asarray(ub)
i, ia = keys.index("boundary01|db"), keys.index("boundary01|angle")
tox = lambda z: LB + (UB - LB) * jax.nn.sigmoid(z)
def obj(z):
    l, a = p.objective_function_aux(tox(z)); return l, (a["sensitivity_loss"], a["is_feasible"])
vg = jax.jit(jax.value_and_grad(obj, has_aux=True))
ev = jax.jit(lambda x: p.objective_function_aux(x)[1]["sensitivity_loss"])
def zof(x): u = np.clip((x - lb) / (ub - lb), 1e-9, 1 - 1e-9); return np.log(u) - np.log1p(-u)
for arm, db, ang in (("sq10", 10 - 1e-6, 90.0), ("vac0", 1e-6, 90.0)):
    x = x0.copy(); x[i] = db; x[ia] = ang; z = zof(x); m = np.zeros_like(z); v = np.zeros_like(z); best = np.inf
    mask = np.ones_like(z); mask[i] = 0.0
    for t in range(1, N + 1):
        (l, (s, f)), g = vg(z); g = np.nan_to_num(np.asarray(g)) * mask
        if bool(f) and float(s) < best: best, zb = float(s), z.copy()
        m = 0.9 * m + 0.1 * g; v = 0.999 * v + 0.001 * g * g
        z = np.clip(z - LR * (m / (1 - 0.9 ** t)) / (np.sqrt(v / (1 - 0.999 ** t)) + 1e-8), -14, 14)
        if t % 50 == 0: print(arm, t, "loss", round(float(s), 4), "feas", bool(f), "best", round(best, 4), flush=True)
    xb = np.asarray(tox(zb)); a = xb[ia]
    xs = xb.copy(); xs[i] = 10 - 1e-6; resp = []
    for da in (0, 90):
        y = xs.copy(); y[ia] = a + da; resp.append(float(ev(y)))
    y = xb.copy(); y[i] = 1e-6; v0 = float(ev(y))
    print(arm, "END best", round(best, 4), "| at best: db10 angle a", round(resp[0], 4), "a+90", round(resp[1], 4),
          "anti-squeeze resp", round(resp[1] - resp[0], 4), "| db0", round(v0, 4), "squeeze gain", round(resp[0] - v0, 4), flush=True)
