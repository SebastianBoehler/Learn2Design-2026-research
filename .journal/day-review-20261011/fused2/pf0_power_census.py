"""PF0 (Nov 1): do generic starts already route the carrier like library designs? Decides whether PF1 is worth building.

PF1 would build starts that route megawatt carrier power through long arms in series on a directional beamsplitter
(the deep class, review-fable/review-physics.md). That is only new if the NC1/GC1 starts that failed lack this routing.
For each of the 20 NC1 targets this traces the carrier in
  generic  NC1 uniform/skeleton/power and GC1 relax/grayplain/gray/grayrelax, best 16 per arm after 1500 steps
  library  INIT1 four-hour S2fTX endpoints on the same target (ctl-r4, orc-r4, orc-r3 seeds 01/02)
and counts hot legs: inter-cell or boundary spaces whose two end mirrors both carry more than 3 MW (1 MW) of carrier
power, and series pairs (two hot legs ending on one directional-beamsplitter cell). CPU only, carrier solve only.

    python pf0_power_census.py > data/pf0-20261101/census.jsonl
"""
import glob, json, os, re, sys

import numpy as np

NC1, GC1, INIT1 = 'data/nc1-20261031/raw', 'data/gc1-20261031/raw', 'data/init1-20261030/raw'


def legs(size=3):
    """(mirror A, mirror B, cell ends) for every space between neighbouring cells or a cell and the boundary."""
    out = []
    for r in range(1, size + 1):
        for c in range(0, size + 1):  # horizontal: right mirror of (r, c) to left mirror of (r, c+1)
            a = f'mr{r}{c}' if c >= 1 else f'm{r}0'
            b = f'ml{r}{c + 1}' if c + 1 <= size else f'm{r}{size + 1}'
            out.append((a, b, [f'{r}{k}' for k in (c, c + 1) if 1 <= k <= size]))
    for c in range(1, size + 1):
        for r in range(0, size + 1):  # vertical: bottom mirror of (r, c) to top mirror of (r+1, c)
            a = f'mb{r}{c}' if r >= 1 else f'm0{c}'
            b = f'mt{r + 1}{c}' if r + 1 <= size else f'm{size + 1}{c}'
            out.append((a, b, [f'{k}{c}' for k in (r, r + 1) if 1 <= k <= size]))
    return out


def tracer(p):
    from differometor.simulate import simulate
    _, _, _, _, names = p._q_metadata
    comp = {}
    for k, v in names.items():
        comp.setdefault(k.split('.')[0], []).append(int(v))
    dbs = {cell for cell, (kind, _) in p._centers.items() if kind == 'directional_beamsplitter'}
    L = [(a, b, ends) for a, b, ends in legs() if a in comp and b in comp]

    def trace(x):
        q = simulate(**{**p._q_arrays, 'optimized_parameters': np.asarray(x)})
        pw = np.abs(np.asarray(q[0]).reshape(-1)) ** 2 / 2.0
        mx = {k: float(pw[ix].max()) for k, ix in comp.items()}
        leg = sorted(((min(mx[a], mx[b]) / 1e6, f'{a}|{b}', ends) for a, b, ends in L), reverse=True)
        hot3 = [l for l in leg if l[0] > 3.0]
        series = sum(1 for i in range(len(hot3)) for j in range(i + 1, len(hot3))
                     if set(hot3[i][2]) & set(hot3[j][2]) & dbs)
        return dict(n3=len(hot3), n1=sum(l[0] > 1.0 for l in leg), series3=series, top_mw=[round(l[0], 3) for l in leg[:4]],
                    top_legs=[l[1] for l in leg[:4]])
    return trace


def main():
    from dfbench.problems import UIFOProblem
    cases = [(f'r4-c{c}', 'r4') for c in range(1, 11)] + [(f'r3-c{c}', 'r3') for c in range(1, 11)]
    only = sys.argv[1:]
    for case, _ in cases:
        if only and case not in only:
            continue
        nc = json.load(open(f'{NC1}/{case}.json'))
        p = UIFOProblem(size=3, n_frequencies=50, topology_seed=nc['topology_seed'])
        tr = tracer(p)
        sources = [(f'nc1-{a}', v) for a, v in nc['arms'].items()]
        sources += [(f'gc1-{a}', v) for a, v in json.load(open(f'{GC1}/{case}.json'))['arms'].items()]
        for arm, v in sources:
            for m, x in zip(v['best16_merit'], v['best16_x']):
                print(json.dumps(dict(case=case, arm=arm, merit=m, **tr(x))), flush=True)
        for f in sorted(glob.glob(f'{INIT1}/*-{case}*/result.json')):
            d = json.load(open(f))
            if d.get('status') == 'success' and d['topology_seed'] == nc['topology_seed']:
                run = os.path.basename(os.path.dirname(f))
                print(json.dumps(dict(case=case, arm='library-4h', run=run, merit=d['best'], **tr(d['best_bounded']))),
                      flush=True)


if __name__ == '__main__':
    main()
