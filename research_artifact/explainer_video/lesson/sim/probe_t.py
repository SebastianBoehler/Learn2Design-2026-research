import json, sys
from common import *
P = Prob('w6-c5-N')
out = open('probe_t.jsonl', 'a')
pw = [i for i, q in enumerate(P.pairs) if 'power' in str(q[1])]
print('power idx', pw, P.x0[pw], flush=True)
i = 3
for d in [-0.3, -0.1, -0.03, -0.01, -0.003, 0.01, 0.03, 0.0922]:
    x = P.x0.copy(); x[i] = min(P.x0[i] + d, 360.0)
    r = P.ev(x); r.update(param=i, delta=d); print(r, flush=True); out.write(json.dumps(r) + '\n'); out.flush()
