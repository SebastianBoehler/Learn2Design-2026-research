"""Power margins of the r4fr3dff best designs (Oct 30, CPU float64): max hard-side power and counts of bright components.

    python r4_power.py <fused2 dir> data/r4-dff-20261029/power-margins.json
"""
import json, sys, os, numpy as np
sys.path.insert(0, sys.argv[1])
import jax; jax.config.update('jax_enable_x64', True)
from prune import power_report
from dfbench.problems import UIFOProblem
HARD, SOFT = 3.5e6, 2e3
out = []
for k in range(1, 11):
    d = json.load(open(f'{sys.argv[1]}/data/r4-dff-20261029/r4fr3dff-c{k}/result.json'))
    p = UIFOProblem(size=3, topology_seed=d['topology_seed'])
    x = np.asarray(d['best_bounded'], float)
    loss, aux = p.objective_function_aux(x) if hasattr(p, 'objective_function_aux') else (None, None)
    rep = power_report(p, x)
    hard = sorted(((v[0], c) for c, v in rep.items()), reverse=True)
    near = [c for v, c in hard if v > 0.9 * HARD]
    big = [c for v, c in hard if v > 1e6]
    soft_near = [c for c, v in rep.items() if 0.9 * SOFT < v[1] <= SOFT * 1.0001]
    row = dict(run=k, topo=d['topology_seed'], best=d['best'], loss=float(loss), max_hard_MW=hard[0][0] / 1e6,
               n_hard_ge_0p9=len(near), n_gt_1MW=len(big), n_soft_near=len(soft_near))
    print(row, flush=True); out.append(row)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
