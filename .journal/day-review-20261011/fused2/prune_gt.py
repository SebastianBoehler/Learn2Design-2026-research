"""Embed GraviTune simplified (pruned) designs back into their parent's full 3x3 template (Oct 19 study).

GraviTune's simplification only deletes nodes and their spaces (checked: no added or orphaned edges). In the
parent template this is exactly: deleted mirror/beamsplitter -> prune.Pruned 'dump' (loss 1, constraint
dropped), deleted laser -> power 0, deleted squeezer -> 0 dB, deleted circulator -> isolated by dumps.
Variants per design (bounded child parameters mapped by name; dead entries at mid-range):

  pruned        dump optics + dumps' constraints dropped        (should equal the child's direct loss)
  constrained   dump optics, dumps' constraints kept            (is the depth feasible in-template with dumps?)
  open-refl     template optics with deleted mirrors R=1-1e-12, constraints dropped (constraint lifting only)
  open-trans    template optics with deleted mirrors R=1e-12, constraints dropped
  template      template optics, R=1-1e-12, all constraints     (nearest competition design)

    python prune_gt.py --gt GT_DIR --parents parents.json --rescored sg_*.json --out gt_embed.jsonl --top 12
"""
import argparse, glob, json, os, sys

import h5py
import jax
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
from prune import Pruned  # noqa: E402

LOSSY = ('mirror', 'beamsplitter')


def load(gt, f, rid):
    import h5_json as h5j
    with h5py.File(f'{gt}/files/{f}') as h:
        run = h['runs'][str(rid)]
        q = h5j.read_h5_json(run['setup_graph'])
        q = json.loads(q) if isinstance(q, str) else q
        raw = np.asarray(h5j.read_h5_json(run['best_parameters']), float).ravel()
        bounds = h5j.read_h5_json(h['experiment_data'])['parameter_type_bounds']
    return q, raw, bounds


def child_values(q, raw, bounds):
    """{(component, property): bounded value} of a GraviTune graph."""
    from differometor.setups import constrain_inter_grid_cell_spaces
    pairs = constrain_inter_grid_cell_spaces(q['parameters'], ['reflectivity', 'tuning', 'db', 'angle', 'power',
                                                               'mass', 'length'])
    assert len(pairs) == len(raw), (len(pairs), len(raw))
    out = {}
    for p, r in zip(pairs, raw):
        mem = p if isinstance(p[0], list) else [p]
        lo, hi = bounds[mem[0][1]]
        for m in mem:
            out[tuple(m)] = lo + (hi - lo) / (1 + np.exp(-r))
    return out


def embed(problem, parent, child, vals):
    """Template x and the deleted-component sets."""
    gone = set(parent['nodes']) - set(child['nodes'])
    comp = {n: parent['nodes'][n]['component'] for n in gone}
    dump = sorted(n for n, c in comp.items() if c in LOSSY)
    bad = [n for n, c in comp.items() if c in ('detector', 'qhd', 'qnoised')]
    lo, hi = problem.bounds
    x, mapped = (np.asarray(lo) + np.asarray(hi)) / 2, 0
    for i, q in enumerate(problem.optimization_pairs):
        mem = q if isinstance(q[0], list) else [q]
        hit = [vals[tuple(m)] for m in mem if tuple(m) in vals]
        if hit:
            x[i], mapped = hit[0], mapped + 1
        elif mem[0][0] in gone and mem[0][1] in ('power', 'db'):
            x[i] = 0.0
    return x, dump, bad, mapped, sorted(n for n, c in comp.items() if c == 'directional_beamsplitter')


def evaluate(topology, x, dump, variant):
    from dfbench.problems import UIFOProblem
    p = UIFOProblem(size=3, topology=topology, n_frequencies=50)
    x = x.copy()
    idx = {tuple(q): i for i, q in enumerate(p.optimization_pairs) if not isinstance(q[0], list)}
    if variant == 'pruned':
        f = Pruned(p, dump=dump).objective_function_aux
    elif variant == 'constrained':
        f = Pruned(p, dump=dump, constraints=False).objective_function_aux
    else:
        for n in dump:
            x[idx[(n, 'reflectivity')]] = 1e-12 if variant == 'open-trans' else 1 - 1e-12
        f = p.objective_function_aux if variant == 'template' else Pruned(p, dump=dump, optics=False).objective_function_aux
    loss, aux = f(jnp.asarray(x))
    return dict(loss=float(loss), sens=float(aux['sensitivity_loss']), feasible=bool(aux['is_feasible']),
                max_soft=float(jnp.max(aux['power_values']['soft'])), max_hard=float(jnp.max(aux['power_values']['hard'])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gt', required=True); ap.add_argument('--parents', required=True)
    ap.add_argument('--rescored', nargs='+', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--top', type=int, default=12)
    ap.add_argument('--variants', default='pruned,constrained,open-refl,open-trans,template')
    a = ap.parse_args()
    sys.path.insert(0, a.gt + '/examples')
    import gravitune_rescore as gr
    ct, bt = gr._tables()
    ok = {r['idx']: r for f in a.rescored for g in glob.glob(f) for r in json.load(open(g)) if 'rescored' in r}
    chain = [c for c in json.load(open(a.parents)) if c['have'] and c['idx'] in ok][:a.top]
    for c in chain:
        parent, praw, pb = load(a.gt, c['parent'], c['prun'])
        child, raw, bounds = load(a.gt, c['file'], 0)
        t = gr.to_topology(parent, ct, bt)
        from dfbench.problems import UIFOProblem
        p = UIFOProblem(size=3, topology=t, n_frequencies=50)
        x, dump, bad, mapped, dbs = embed(p, parent, child, child_values(child, raw, bounds))
        px = embed(p, parent, parent, child_values(parent, praw, pb))[0]
        row = dict(idx=c['idx'], file=c['file'], topology=t, child_direct=ok[c['idx']]['rescored'],
                   parent_template=float(p.objective_function(jnp.asarray(px))),
                   n_dump=len(dump), n_mapped=mapped, n_child_params=len(raw), deleted_dbs=dbs, unsupported=bad)
        if not bad:
            for v in a.variants.split(','):
                row[v] = evaluate(t, x, dump, v)
        print(json.dumps(row), flush=True)
        with open(a.out, 'a') as fh:
            fh.write(json.dumps(row) + '\n')


if __name__ == '__main__':
    main()
