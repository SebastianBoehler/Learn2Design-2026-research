"""MEASURED 2-D slice through the case-6 endpoint (w6-c5-N, 184 params, loss -0.3046).
x: all four laser powers scaled together by s (same direction as r3diag power_scale; not clipped, as in r3diag)
y: tuning of ONE mirror, mr11 (param 3, base 359.907721 deg), offset d; upper bound 360 deg -> d_max = +0.092279
Everything else fixed. One objective_function_aux call per grid point. Resumable."""
import json, os
from common import *
P = Prob('w6-c5-N')
PW = [i for i, q in enumerate(P.pairs) if 'power' in str(q[1])]
TI = 3
S = [1.0, 0.9, 1.1, 0.8, 1.05, 1.02, 0.95, 0.7, 0.6, 0.5, 1.2]
DMAX = 360.0 - P.x0[TI]
D = [0.0, -0.01, -0.03, -0.1, -0.3, 0.015, 0.03, 0.05, DMAX, -0.015, -0.05, -0.2, -0.13, -0.08]
fn = 'grid.jsonl'
done = set()
if os.path.exists(fn):
    for l in open(fn): r = json.loads(l); done.add((r['s'], round(r['d'], 9)))
out = open(fn, 'a')
order = [(s, d) for s in S for d in D]
for s, d in order:
    if (s, round(d, 9)) in done: continue
    x = P.x0.copy(); x[PW] = P.x0[PW] * s; x[TI] = min(P.x0[TI] + d, 360.0)
    r = P.ev(x); r.update(s=s, d=d)
    print(r, flush=True); out.write(json.dumps(r) + '\n'); out.flush()
print('GRID DONE', flush=True)
