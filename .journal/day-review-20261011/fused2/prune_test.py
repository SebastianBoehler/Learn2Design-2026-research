"""Loss-removal test (Oct 19): how much do the template's fixed 5 ppm component losses limit our deep designs?

For each design (JSONL/result.json rows with topology_seed, best, best_bounded) the loss is re-evaluated with plain
differometor on the unchanged template ('base') and after rebuilding the UIFO setups with component loss 0 on
(a) every mirror/beamsplitter ('all'), (b) mirrors/beamsplitters the design leaves transparent, reflectivity <= 1e-6
('transparent' = in-template pruning), (c) those it leaves fully reflective, reflectivity >= 1 - 1e-6 ('reflective').

    python prune_test.py --designs a.jsonl --out prune.jsonl
"""
import argparse, glob, json
from collections import defaultdict
from pathlib import Path

import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402
from differometor.simulate import run_build_step  # noqa: E402


def rows(patterns):
    out = []
    for pat in patterns:
        for f in sorted(glob.glob(pat)):
            text = Path(f).read_text()
            items = [json.loads(l) for l in text.splitlines() if l.strip()] if f.endswith('.jsonl') else [json.loads(text)]
            out += [r for r in items if r.get('best_bounded') and r.get('topology_seed') is not None]
    return out


def rebuild(p, zero_loss):
    for s in p._setup:
        for name, data in s.nodes(data=True):
            props = data.get('properties', {})
            if 'loss' in props:
                props['loss'] = 0.0 if name in zero_loss else 5e-6
    for attr, s in zip(('_q', '_ampl', '_freq'), p._setup):
        arrays, *meta = run_build_step(s, [("f", "frequency")], p._frequencies, p._optimization_pairs)
        setattr(p, attr + '_arrays', arrays); setattr(p, attr + '_metadata', meta)
    p._build_objective_function()


def evaluate(p, x):
    loss, aux = p.objective_function_aux(jnp.asarray(x))
    return float(loss), bool(np.asarray(aux['is_feasible']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--designs', nargs='+', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--per-topology', type=int, default=1)
    a = ap.parse_args()
    from dfbench.problems import UIFOProblem
    by = defaultdict(list)
    for r in rows(a.designs):
        by[int(r['topology_seed'])].append(r)
    with open(a.out, 'a') as fh:
        for topo, rs in sorted(by.items()):
            p = UIFOProblem(size=3, topology_seed=topo)
            lossy = [n for n, d in p._setup[0].nodes(data=True) if 'loss' in d.get('properties', {})]
            for r in sorted(rs, key=lambda r: r['best'])[:a.per_topology]:
                x = np.asarray(r['best_bounded'], float)
                refl = {q[0]: v for q, v in zip(p.optimization_pairs, x) if q[1] == 'reflectivity' and isinstance(q[0], str)}
                sets = dict(base=set(), all=set(lossy),
                            transparent={n for n in lossy if refl.get(n, 0.5) <= 1e-6},
                            reflective={n for n in lossy if refl.get(n, 0.5) >= 1 - 1e-6})
                row = dict(topology_seed=topo, stored=r['best'], n_lossy=len(lossy),
                           **{f'n_{k}': len(v) for k, v in sets.items() if k != 'base'})
                for k, zs in sets.items():
                    rebuild(p, zs)
                    row[f'loss_{k}'], row[f'feasible_{k}'] = evaluate(p, x)
                rebuild(p, set())
                fh.write(json.dumps(row) + '\n'); fh.flush()
                print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)


if __name__ == '__main__':
    main()
