"""Release check for optimized designs (Oct 18): loss, feasibility and gradient of each design under three cores.

For every design (JSONL rows or result.json files with topology_seed, best, best_bounded) it evaluates
value_and_grad in bounded x with (a) plain differometor 0.0.5 (the competition simulator), (b) the refined
reference (3 float64 refinement steps per dense solve, differometor_fast.reference) and (c) the fast default
engine, and writes one JSONL row with the losses, feasibility flags, relative loss errors and the max-norm
relative gradient errors of (a) and (c) against (b). Designs are grouped by (topology, band) so each core compiles once; rows with a 'band' field (fused_runner --band)
are evaluated on that GraviTune grid.

    python verify_designs.py --designs 'runs/fac1-*/result.json' designs_r3.jsonl --out verify/x.jsonl [--x64]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--designs', nargs='+', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    import differometor_fast as dff
    from differometor_fast.reference import differometor_eval_core, refined_eval_core, value_and_grad_x
    groups = defaultdict(list)
    for r in read(a.designs):
        groups[(r['topology_seed'], r['band'])].append(r)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if Path(a.out).exists():
        done = {json.loads(l)['source'] for l in open(a.out)}
    with open(a.out, 'a') as fh:
        for (topo, band), rows in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1] or '')):
            rows = [r for r in rows if r['source'] not in done]
            if not rows:
                continue
            t0 = time.time()
            if band:  # GraviTune band: plain UIFOProblem on that grid (differometor-fast >= 6025ae7)
                from differometor_fast.grids import make_uifo_problem
                from differometor_fast.uifo import resolve_grid
                plain = make_uifo_problem(resolve_grid(band), size=3, topology_seed=topo)
                try:
                    fast = dff.make_fast_problem(topo, band=band)
                except NotImplementedError:  # bands verified for the dense fallback only (<= 10 Hz)
                    fast = dff.make_fast_problem(topo, band=band, kind="dense")
            else:
                plain = UIFOProblem(size=3, topology_seed=topo)
                fast = dff.make_fast_problem(topo)
            cores = dict(plain=value_and_grad_x(plain, differometor_eval_core(plain)),
                         refined=value_and_grad_x(plain, refined_eval_core(plain, steps=3)),
                         fast=value_and_grad_x(fast, fast._eval_core))
            for r in rows:
                x = jnp.asarray(r['x'], dtype=jnp.float64)
                out = {}
                for name, f in cores.items():
                    (v, aux), g = f(x)
                    out[name] = (float(v), bool(np.asarray(aux['is_feasible'])), np.asarray(g, float))
                ref_v, _, ref_g = out['refined']
                gscale = max(float(np.max(np.abs(ref_g))), 1e-300)
                row = dict(source=r['source'], topology_seed=topo, band=band, stored=r['stored'],
                           **{f'loss_{k}': out[k][0] for k in out}, **{f'feasible_{k}': out[k][1] for k in out},
                           **{f'loss_rel_{k}': abs(out[k][0] - ref_v) / max(abs(ref_v), 1e-300) for k in ('plain', 'fast')},
                           **{f'grad_rel_{k}': float(np.max(np.abs(out[k][2] - ref_g))) / gscale for k in ('plain', 'fast')})
                fh.write(json.dumps(row) + '\n'); fh.flush()
            print(f'topology {topo} band {band}: {len(rows)} designs, {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
