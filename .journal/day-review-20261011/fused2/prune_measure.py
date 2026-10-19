"""Pruning measurements on our deep designs (Oct 19 study), CPU, float64.

Per design (best row per topology): power report of the transparent components, then four variants
evaluated at the stored x (no re-optimisation) and after --steps of Adam in sigmoid z-space:

  template     unpruned problem (control: what the same Adam budget buys without pruning)
  pruned       merge transparent components: optics -> identity, their power constraints dropped
  constraints  constraint lifting only (template optics, 5 ppm loss, R from x)
  optics       loss/optics removal only (their constraints kept)

    python prune_measure.py --designs a.jsonl [b.jsonl] --out measure.jsonl --n-designs 4 --steps 300
"""
import argparse, json, os, sys, time
from pathlib import Path

import jax
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prune import Pruned, power_report, transparent_set  # noqa: E402

VARIANTS = dict(template=None, pruned=dict(), constraints=dict(optics=False), optics=dict(constraints=False))
SOFT, HARD = 2e3, 3.5e6


def best_rows(paths, n):
    rows = []
    for f in paths:
        rows += [json.loads(l) for l in Path(f).read_text().splitlines() if l.strip()]
    best = {}
    for r in sorted((r for r in rows if r.get('best_bounded') and r.get('best') is not None), key=lambda r: r['best']):
        best.setdefault(int(r['topology_seed']), r)
    return list(best.values())[:n]


def objective(topo, variant, merge):
    from dfbench.problems import UIFOProblem
    p = UIFOProblem(size=3, topology_seed=topo)
    kw = VARIANTS[variant]
    if kw is None:
        return p, p.objective_function_aux
    return p, Pruned(p, merge=merge, **kw).objective_function_aux


def adam(f, lo, hi, x0, steps, lr0, lr1, keep=None):
    """Adam on z (x = lo + (hi-lo) sigmoid z); returns best feasible (loss, x) and a short curve."""
    u = np.clip((x0 - lo) / (hi - lo), 1e-15, 1 - 1e-15)
    z = jnp.asarray(np.log(u) - np.log1p(-u))
    lo, hi = jnp.asarray(lo), jnp.asarray(hi)

    def g(z):
        loss, aux = f(lo + (hi - lo) * jax.nn.sigmoid(z))
        return loss, aux
    vg = jax.jit(jax.value_and_grad(g, has_aux=True))
    m = v = jnp.zeros_like(z)
    best, bx, curve = np.inf, x0, []
    for t in range(1, steps + 1):
        (loss, aux), gr = vg(z)
        if bool(aux['is_feasible']) and float(loss) < best:
            best, bx = float(loss), np.asarray(lo + (hi - lo) * jax.nn.sigmoid(z))
        lr = lr0 * (lr1 / lr0) ** ((t - 1) / max(steps - 1, 1))
        m = 0.9 * m + 0.1 * gr
        v = 0.999 * v + 0.001 * gr ** 2
        z = z - lr * (m / (1 - 0.9 ** t)) / (jnp.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
        if t == 1 or t % 50 == 0:
            curve.append((t, float(loss), bool(aux['is_feasible'])))
    (loss, aux), _ = vg(z)
    if bool(aux['is_feasible']) and float(loss) < best:
        best, bx = float(loss), np.asarray(lo + (hi - lo) * jax.nn.sigmoid(z))
    return best, bx, curve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--designs', nargs='+', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--n-designs', type=int, default=4); ap.add_argument('--skip', type=int, default=0); ap.add_argument('--tol', type=float, default=1e-11); ap.add_argument('--steps', type=int, default=300)
    ap.add_argument('--lr', type=float, nargs=2, default=(0.01, 0.001))
    ap.add_argument('--variants', default=','.join(VARIANTS))
    ap.add_argument('--save-x', default=None, help='JSONL of re-optimised designs (pruned variant)')
    a = ap.parse_args()
    from dfbench.problems import UIFOProblem
    for r in best_rows(a.designs, a.skip + a.n_designs)[a.skip:]:
        topo, x = int(r['topology_seed']), np.asarray(r['best_bounded'], float)
        p0 = UIFOProblem(size=3, topology_seed=topo)
        merge = sorted(transparent_set(p0, x, a.tol))
        rep = power_report(p0, x)
        trans = {n: rep[n] for n in merge}
        row = dict(topology_seed=topo, stored=r['best'], tol=a.tol, n_merge=len(merge), merge=merge,
                   trans_soft_max=max((s for h, s in trans.values()), default=0.0),
                   trans_near_soft_limit=sum(s > 0.9 * SOFT for h, s in trans.values()),
                   all_near_soft_limit=sorted(n for n, (h, s) in rep.items() if s > 0.9 * SOFT),
                   max_hard=max(h for h, s in rep.values()))
        for v in a.variants.split(','):
            t0 = time.time()
            p, f = objective(topo, v, merge)
            loss, aux = f(jnp.asarray(x))
            out = dict(at_x=float(loss), at_x_sens=float(aux['sensitivity_loss']), at_x_feasible=bool(aux['is_feasible']))
            if a.steps:
                lo, hi = np.asarray(p.bounds[0], float), np.asarray(p.bounds[1], float)
                best, bx, curve = adam(f, lo, hi, x, a.steps, *a.lr)
                out.update(reopt=best, curve=curve)
                if a.save_x and v == 'pruned' and np.isfinite(best):
                    with open(a.save_x, 'a') as fh:
                        fh.write(json.dumps(dict(topology_seed=topo, best=best, best_bounded=bx.tolist(),
                                                 merge=merge, source=r.get('src') or r.get('source'))) + '\n')
            out['seconds'] = round(time.time() - t0, 1)
            row[v] = out
            print(topo, v, {k: w for k, w in out.items() if k != 'curve'}, flush=True)
        with open(a.out, 'a') as fh:
            fh.write(json.dumps(row) + '\n')


if __name__ == '__main__':
    main()
