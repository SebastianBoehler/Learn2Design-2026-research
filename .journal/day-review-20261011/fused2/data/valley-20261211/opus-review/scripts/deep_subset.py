"""Evaluate deep endpoints + 1e-12 perturbations under one core; dump raw arrays."""
import sys, json, gc; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np, jax
from lab.valley.evaluator import make_objective, Evaluator
core, out = sys.argv[1], sys.argv[2]
rows=[json.loads(l) for l in open('/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.journal/day-review-20261011/fused2/data/st1-20261128/starts.jsonl')]
K=16; res=[]
if len(sys.argv)>3: rows=[r for r in rows if r['case'] in sys.argv[3].split(',')]
for r in rows:
    obj,info=make_objective(r['topology_seed'],core)
    ev=Evaluator(obj,np.sqrt(2.)); ch=ev.chart
    x=np.asarray(r['best_bounded']); y0=ch.inverse(x)
    rng=np.random.default_rng(12345)
    u=rng.normal(size=(K,len(y0))); u/=np.linalg.norm(u,axis=1,keepdims=True)
    Y=np.concatenate([y0[None], y0+1e-12*u, y0-1e-12*u, y0+1e-8*u[:4], y0+1e-6*u[:4]])
    obj.start_logging()
    B=[ev.evaluate(Y[i:i+4]) for i in range(0,len(Y),4)]
    cat=lambda f: np.concatenate([getattr(b,f) for b in B])
    # direct bounded evaluation (no chart)
    Ld,Gd,Ad=obj.vmap_value_and_grad_aux(np.asarray(x)[None])
    res.append(dict(case=r['case'],seed=r['topology_seed'],recorded=r['best'],core=info.get('package',core),
        version=info.get('difo_version'),direct_loss=float(Ld[0]),direct_sens=float(Ad['sensitivity_loss'][0]),
        direct_feasible=bool(Ad['is_feasible'][0]),y=Y.tolist(),loss=cat('losses').tolist(),sens=cat('sensitivity').tolist(),
        pen=cat('penalties').tolist(),feas=cat('feasible').tolist(),grad=cat('gradients').tolist(),
        bounded0=cat('bounded')[0].tolist()))
    print(r['case'],core,res[-1]['loss'][0],res[-1]['direct_loss'],r['best'],flush=True)
    del obj,ev,ch; jax.clear_caches(); gc.collect()
json.dump(res,open(out,'w'))
