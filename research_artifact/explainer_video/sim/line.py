"""MEASURED straight-line cut between two endpoints on the SAME layout (case 5, topology 1795982962, 201 params).
A = w5-c4-N (N, 4 h, loss 0.4024)   C = w4-c4-sqzloose (4 h, loss 0.1222)
x(t) = A + t (C - A) in bounded parameter coordinates (each knob moves in a straight line). Resumable."""
import json, os
from common import *
PA = Prob('w5-c4-N'); C = np.array(load('w4-c4-sqzloose')['best_bounded'])
assert load('w4-c4-sqzloose')['topology_seed'] == PA.d['topology_seed']
T = [0.0, 1.0, 0.5, 0.25, 0.75, 0.1, 0.9, 0.05, 0.95, 0.02, 0.98, 0.375, 0.625, -0.05, 1.05]
fn = 'line.jsonl'
done = set()
if os.path.exists(fn):
    for l in open(fn): done.add(round(json.loads(l)['t_'], 6))
out = open(fn, 'a')
for t in T:
    if round(t, 6) in done: continue
    x = np.clip(PA.x0 + t * (C - PA.x0), PA.lo, PA.hi)
    r = PA.ev(x); r.update(t_=t); print(r, flush=True); out.write(json.dumps(r) + '\n'); out.flush()
print('LINE DONE', flush=True)
