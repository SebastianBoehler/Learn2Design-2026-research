"""Robustness check for released designs (Oct 19): how much do loss and feasibility move under small parameter changes?

Perturbations are in physical units, K random directions d ~ N(0, 1) per size, clipped to the box:
  'static' family (reflectivity, mass, length, power, db): reflectivity as logit(R) + eps * d (a relative change of
  both R and 1 - R, like a coating tolerance), the others as x * (1 + eps * d); sizes --eps-rel (default 1e-4 1e-3 1e-2).
  'phase' family (tuning, angle): x + eps_deg * d in degrees (1 deg of tuning is ~3 nm of mirror displacement at
  1064 nm); sizes --eps-deg (default 1e-6 1e-4 1e-2).
Loss + penalty and feasibility come from the fast default engine (exact to ~1e-10 against the refined reference);
the max-norm gradient in bounded x is recorded too. One JSONL row per design.

    python sensitivity_designs.py --designs a.jsonl --out sens.jsonl [--k 16]
"""
import argparse, glob, json, time
from collections import defaultdict
from pathlib import Path

import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402


def read(patterns):
    rows = []
    for pat in patterns:
        for f in sorted(glob.glob(pat)):
            text = Path(f).read_text()
            items = [json.loads(l) for l in text.splitlines() if l.strip()] if f.endswith('.jsonl') else [json.loads(text)]
            for i, r in enumerate(items):
                if r.get('best_bounded') and r.get('topology_seed') is not None and r.get('status', 'success') == 'success':
                    rows.append(dict(topology_seed=int(r['topology_seed']), stored=r.get('best'), x=r['best_bounded'],
                                     band=r.get('band'), source=f if len(items) == 1 else f'{f}#{i}'))
    return rows


STATIC = ('reflectivity', 'mass', 'length', 'power', 'db')
PHASE = ('tuning', 'angle')


def perturb(x, lb, ub, kinds, family, eps, k, rng):
    d = rng.standard_normal((k, len(x)))
    out = np.repeat(x[None], k, axis=0)
    for i, kind in enumerate(kinds):
        if family == 'phase' and kind in PHASE:
            out[:, i] = x[i] + eps * d[:, i]
        elif family == 'static' and kind == 'reflectivity':
            r = np.clip(x[i], 1e-15, 1 - 1e-15)
            out[:, i] = 1.0 / (1.0 + np.exp(-(np.log(r / (1 - r)) + eps * d[:, i])))
        elif family == 'static' and kind in STATIC:
            out[:, i] = x[i] * (1.0 + eps * d[:, i])
    return np.clip(out, lb, ub)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--designs', nargs='+', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--eps-rel', type=float, nargs='+', default=[1e-4, 1e-3, 1e-2])
    ap.add_argument('--eps-deg', type=float, nargs='+', default=[1e-6, 1e-4, 1e-2]); ap.add_argument('--k', type=int, default=16)
    ap.add_argument('--seed', type=int, default=20261019)
    a = ap.parse_args()
    import differometor_fast as dff
    from differometor_fast.reference import objective_x
    groups = defaultdict(list)
    for r in read(a.designs):
        groups[(r['topology_seed'], r['band'])].append(r)
    done = {json.loads(l)['source'] for l in open(a.out)} if Path(a.out).exists() else set()
    with open(a.out, 'a') as fh:
        for (topo, band), rows in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1] or '')):
            rows = [r for r in rows if r['source'] not in done]
            if not rows:
                continue
            t0 = time.time()
            if band:  # GraviTune band; dense fallback on bands the registry verifies for it only
                try:
                    p = dff.make_fast_problem(topo, band=band)
                except NotImplementedError:
                    p = dff.make_fast_problem(topo, band=band, kind="dense")
            else:
                p = dff.make_fast_problem(topo)
            f = objective_x(p, p._eval_core)
            fv = jax.jit(jax.vmap(lambda x: (lambda v, aux: (v, aux['is_feasible']))(*f(x))))
            fg = jax.jit(jax.grad(lambda x: f(x)[0]))
            lb, ub = (np.asarray(b, float) for b in p.bounds)
            kinds = [q[1] if isinstance(q[1], str) else str(q[1]) for q in p.optimization_pairs]
            for r in rows:
                x = np.asarray(r['x'], float)
                rng = np.random.default_rng(a.seed)
                v0, feas0 = (np.asarray(t) for t in fv(jnp.asarray(x[None])))
                row = dict(source=r['source'], topology_seed=topo, band=band, stored=r['stored'], loss=float(v0[0]),
                           feasible=bool(feas0[0]), grad_max=float(np.max(np.abs(np.asarray(fg(jnp.asarray(x)))))),
                           at_bound=int(np.sum((x - lb <= 1e-9 * (ub - lb)) | (ub - x <= 1e-9 * (ub - lb)))))
                for fam, sizes in (('static', a.eps_rel), ('phase', a.eps_deg)):
                    for eps in sizes:
                        v, feas = (np.asarray(t) for t in fv(jnp.asarray(perturb(x, lb, ub, kinds, fam, eps, a.k, rng))))
                        key = f'{fam}_{eps:g}'
                        row[f'dmax_{key}'] = float(np.max(np.abs(v - v0[0])))
                        row[f'dmed_{key}'] = float(np.median(v - v0[0]))
                        row[f'feasfrac_{key}'] = float(np.mean(feas))
                fh.write(json.dumps(row) + '\n'); fh.flush()
            print(f'topology {topo}: {len(rows)} designs, {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
