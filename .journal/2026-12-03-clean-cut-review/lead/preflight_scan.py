"""Preflight A: on cap-calibrated heavy-mass template starts, scan light arm mirrors x SRM detuning x arm detuning.
Stock objective, x64, CPU. Question: does any light-mass setting beat the heavy start at fixed optics + detuning?"""
import itertools, json, sys
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np, jax, jax.numpy as jnp
jax.config.update('jax_enable_x64', True)
sys.path.insert(0, 'lab/dx1')
from dfbench.problems import UIFOProblem
import template as T

BL = Path('.journal/2026-12-02-deeper-search/overnight/blind')
OUT = Path('.journal/2026-12-03-clean-cut-review/lead/preflight-scan.jsonl')
MASS = [200.0, 10.0, 1.0, 0.1, 0.01]
DS = [0.0] + [s * v for v in (0.03, 0.3, 3.0, 30.0) for s in (1, -1)]      # SRM tuning offset, deg
DA = [0.0] + [s * v for v in (0.003, 0.03, 0.3) for s in (1, -1)]          # differential ETM tuning offset, deg

def run(case):
    inp = json.loads((BL / f'input-{case}.json').read_text()); res = json.loads((BL / f'result-{case}.json').read_text())
    t = inp['template']; t['center'] = tuple(t['center'])
    with redirect_stdout(sys.stderr):
        p = UIFOProblem(size=3, topology_seed=inp['row']['topology_seed'])
    x0 = np.asarray(res['start']['design'], float)
    names = [str(q[0]) for q in p.optimization_pairs]; prop = [str(q[-1]) for q in p.optimization_pairs]
    ix = {(n, pr): k for k, (n, pr) in enumerate(zip(names, prop))}
    r, c = t['center']
    itm = [f"{T.MIR[a]}{r}{c}" for a in t['arms']]; etm = [T.neighbour_mirror(t['center'], a) for a in t['arms']]
    srm = f"{T.MIR[t['out']]}{r}{c}"
    mk = lambda n: ix.get((n + 'sus', 'mass'))
    groups = {'etm': etm, 'itm': itm, 'arm4': etm + itm, 'srm': [srm], 'etm+srm': etm + [srm]}
    f = jax.jit(lambda x: (lambda a: (a['sensitivity_loss'], a['is_feasible']))(p.objective_function_aux(x)[1]))
    lb, ub = np.asarray(p.bounds[0]), np.asarray(p.bounds[1])
    seen = set()
    with OUT.open('a') as fh:
        for g, ms in groups.items():
            mi = [mk(n) for n in ms]
            if any(i is None for i in mi): continue
            for m, ds, da in itertools.product(MASS, DS, DA):
                if m == 200.0:
                    if (ds, da) in seen: continue
                    seen.add((ds, da)); g_ = 'heavy'
                else: g_ = g
                x = x0.copy(); x[mi] = m
                x[ix[(srm, 'tuning')]] += ds
                x[ix[(etm[0], 'tuning')]] += da; x[ix[(etm[1], 'tuning')]] -= da
                l, fe = f(jnp.asarray(np.clip(x, lb, ub)))
                fh.write(json.dumps(dict(case=case, group=g_, mass=m, d_srm=ds, d_arm=da, loss=float(l), feasible=bool(fe))) + '\n'); fh.flush()
    X = []
    base = float(p.objective_function_aux(jnp.asarray(x0))[1]['sensitivity_loss'])
    print(case, 'start', round(base, 4), 'roles', dict(itm=itm, etm=etm, srm=srm), 'n', len(X), flush=True)

for c in sys.argv[1:] or ('c9', 'c2'):
    run(c)
