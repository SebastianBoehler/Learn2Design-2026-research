import json, sys, numpy as np, jax
jax.config.update("jax_enable_x64", True)
from dfbench.problems import UIFOProblem
E=json.load(open('assets/lib-v2.json'))['entries'][800:]
best=min(e['loss'] for e in E)
for e in [x for x in E if abs(x['loss']-best)<1e-9]:
    p=UIFOProblem(size=3, topology=e['topology'])
    keys=[f"{repr(q[0])}|{repr(q[1])}" for q in p.optimization_pairs]
    miss=[k for k in keys if k not in e['kv']]
    x=np.array([e['kv'].get(k, np.nan) for k in keys])
    l,aux=p.objective_function_aux(x) if not miss else (None,None)
    print('rot',e.get('rotation',0),'stored',e['loss'],'eval',None if l is None else float(l),'feasible',None if aux is None else bool(aux['is_feasible']),'missing',len(miss),flush=True)
