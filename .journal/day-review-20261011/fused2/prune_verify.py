"""Verify prune.Pruned against explicit graph surgery evaluated directly in differometor (float64).

dump  : delete the component, its suspension, its spaces and their signals (GraviTune simplification).
merge : delete the mirror and join its two spaces into one space of the summed length (fixed at x),
        carrying one strain signal of the common phase.
In the explicit graphs the deleted components simply have no power constraint.

    python prune_verify.py --designs designs_r3.jsonl --n-designs 3 --out verify.jsonl
"""
import argparse, copy, json, sys, os
from pathlib import Path

import jax
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prune import Pruned, transparent_set, reflectivities  # noqa: E402


def _members(q):
    return q if isinstance(q[0], list) else [q]


def _drop_names(data, names):
    """Delete nodes `names`, their suspensions, incident edges and signals on those edges/nodes."""
    nodes, edges = data['nodes'], data['edges']
    gone_edges = {k for k in edges if k.split('_')[0] in names or k.split('_', 1)[1] in names}
    for k in gone_edges:
        del edges[k]
    gone = set(names) | {k for k, v in nodes.items() if v.get('target') in names}
    ends = {n for k in edges for n in (k.split('_')[0], k.split('_', 1)[1])}
    gone |= {k for k, v in nodes.items() if v['component'] in ('laser', 'squeezer') and k not in ends}
    gone |= {k for k, v in nodes.items() if v['component'] == 'signal' and v.get('target') in gone_edges | gone}
    for k in gone:
        nodes.pop(k, None)
    data['parameters'] = [q for q in data['parameters'] if q[0] not in gone | gone_edges]
    return gone | gone_edges


def surgery(problem, x, dump=(), merge=()):
    """Explicit graphs (q, ampl, freq) + kept parameter pairs and their indices in x."""
    pairs = list(problem._optimization_pairs)
    vals = dict(zip(map(json.dumps, pairs), np.asarray(x)))
    out = []
    from differometor.setups import uifo
    fresh = [uifo(size=3, mode=m, random=m == 'space_modulation', centers=problem._centers,
                  boundaries=problem._boundaries)[0]
             for m in ('space_modulation', 'amplitude_modulation', 'frequency_modulation')]
    for s in fresh:
        d = s.to_data()
        d = json.loads(d) if isinstance(d, str) else copy.deepcopy(d)
        joins = []
        for m in merge:  # record the two spaces before deleting
            inc = [(k, e) for k, e in d['edges'].items() if m in (k.split('_')[0], k.split('_', 1)[1])]
            assert len(inc) == 2, (m, inc)
            ends, length, phases = [], 0.0, set()
            for k, e in inc:
                a, b = k.split('_')[0], k.split('_', 1)[1]
                other, port = (b, e['target_port']) if a == m else (a, e['source_port'])
                ends.append((other, port))
                key = next((json.dumps(q) for q in pairs if [k, 'length'] in _members(q)), None)
                length += float(vals[key]) if key else float(e['properties']['length'])
                sig = [v for v in d['nodes'].values() if v['component'] == 'signal' and v.get('target') == k]
                phases |= {float(v['properties']['phase']) % 360 for v in sig}
            assert len(phases) <= 1, (m, phases)
            joins.append((ends, length, phases))
        removed = _drop_names(d, set(dump) | set(merge))
        for (src, dst), length, phases in joins:
            name = f'{src[0]}_{dst[0]}'
            d['edges'][name] = dict(properties=dict(length=length, refractive_index=1.0),
                                    source_port=src[1], target_port=dst[1])
            if phases:
                d['nodes']['s' + name] = dict(component='signal', target=name,
                                              properties=dict(amplitude=1.0, phase=phases.pop()))
        out.append(d)
    keep, kept_pairs = [], []
    for i, q in enumerate(pairs):
        mem = [mm for mm in _members(q) if mm[0] not in removed]
        if mem:
            keep.append(i)
            kept_pairs.append(mem if isinstance(q[0], list) and len(mem) > 1 else mem[0])
    return out, kept_pairs, np.asarray(keep)


def explicit_eval(problem, graphs, pairs, keep, x):
    from differometor.setups import Setup
    from differometor.simulate import run_build_step, simulate
    from differometor.utils import calculate_powers, calculate_sensitivities
    p, res = problem, []
    xs = jnp.asarray(np.asarray(x)[keep])
    for g in graphs:
        arrays, *meta = run_build_step(Setup.from_data(g), [('f', 'frequency')], p._frequencies, pairs)
        res.append((*simulate(**{**arrays, 'optimized_parameters': xs}), *meta))
    sens = calculate_sensitivities(res, p._sensitivity_function, p._frequencies, p._homodyne, p._signal_floor)
    powers = calculate_powers(res[0][0], *res[0][3:7])
    loss, penalty, _ = p._calculate_loss(sens, p._target_sensitivities, powers)
    feas = all(bool(jnp.all(w.squeeze(1) <= t)) for w, t in zip(powers, (3.5e6, 2e3, 1e-2)))
    return float(loss + penalty), float(loss), feas


def check(topo, x, dump=(), merge=(), label='', shifts=((None, 0.0),)):
    """Pruned vs explicit surgery; `shifts` = candidate (component, tuning offset) applied to the explicit x
    (a merged mirror's -i transmission phase is a microscopic lambda/4 offset, absorbed by a neighbour's tuning)."""
    from dfbench.problems import UIFOProblem
    p = UIFOProblem(size=3, topology_seed=topo)
    idx = {tuple(q): i for i, q in enumerate(p.optimization_pairs) if not isinstance(q[0], list)}
    pp = Pruned(UIFOProblem(size=3, topology_seed=topo), dump=dump, merge=merge)
    total, aux = pp.objective_function_aux(jnp.asarray(x))
    best = None
    for comp, d in shifts:
        x2 = np.array(x, float)
        if comp is not None:
            x2[idx[(comp, 'tuning')]] += d
        graphs, pairs, keep = surgery(p, x2, dump=dump, merge=merge)
        e = explicit_eval(p, graphs, pairs, keep, x2)
        if best is None or abs(e[0] - float(total)) < abs(best[0][0] - float(total)):
            best = (e, comp, d)
    (e_total, e_loss, e_feas), comp, d = best
    row = dict(label=label, topology_seed=topo, n_dump=len(dump), n_merge=len(merge), shift=[comp, d],
               explicit=e_total, explicit_sens=e_loss, explicit_feasible=e_feas,
               pruned=float(total), pruned_sens=float(aux['sensitivity_loss']),
               pruned_feasible=bool(aux['is_feasible']), abs_diff=abs(e_total - float(total)))
    print(json.dumps(row), flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--designs', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--n-designs', type=int, default=3); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--vacfix', action='store_true', help='vacuum at open circulator ports (vacfix.py)')
    a = ap.parse_args()
    if a.vacfix:
        import vacfix
        vacfix.enable()
    from dfbench.problems import UIFOProblem
    rows = [json.loads(l) for l in Path(a.designs).read_text().splitlines() if l.strip()]
    rows = [r for r in rows if r.get('best_bounded')]
    best = {}
    for r in sorted(rows, key=lambda r: r['best']):
        best.setdefault(int(r['topology_seed']), r)
    rng = np.random.default_rng(a.seed)
    with open(a.out, 'a') as fh:
        for topo, r in list(best.items())[:a.n_designs]:
            x = np.asarray(r['best_bounded'], float)
            p = UIFOProblem(size=3, topology_seed=topo)
            refl = reflectivities(p, x)
            mirrors = sorted(n for n in refl if n.startswith('m'))
            trans = set(transparent_set(p, x))
            edges = [(u, w) for u, w, _ in p._setup[0].edges(data=True)]
            cases = [('identity', dict()), ('dump-random3', dict(dump=list(rng.choice(mirrors, 3, replace=False)))),
                     ('dump-reflective', dict(dump=[max(refl, key=refl.get)]))]
            for m in sorted(n for n in trans if n.startswith('m')):  # merges ending on a non-transparent mirror
                outer = [w if u == m else u for u, w in edges if m in (u, w) and not 'center' in u + w]
                if len(outer) == 1 and outer[0] in refl and outer[0] not in trans:
                    cases.append((f'merge-{m}', dict(merge=[m], shifts=[(outer[0], dd) for dd in (0.0, 90.0, -90.0)])))
            for label, kw in cases[:6]:
                try:
                    fh.write(json.dumps(check(topo, x, label=label, **kw)) + '\n'); fh.flush()
                except AssertionError as ex:
                    print('skip', label, ex, flush=True)


if __name__ == '__main__':
    main()
