"""What do the light mirrors in our ten ST1 endpoints look like (R, tuning offset from resonance, neighbours)?"""
import json, sys
from contextlib import redirect_stdout
import numpy as np, jax
jax.config.update('jax_enable_x64', True)
from dfbench.problems import UIFOProblem
ST1='.journal/day-review-20261011/fused2/data/st1-20261128/finals.jsonl'
p3={r['case']:r for l in open(ST1) if (r:=json.loads(l))['label']=='p3'}
for c in sorted(p3,key=lambda s:int(s[1:])):
    r=p3[c]
    with redirect_stdout(sys.stderr): p=UIFOProblem(size=3,topology_seed=r['topology_seed'])
    x=np.asarray(r['best_bounded']); pairs=p.optimization_pairs
    if c=='c1':
        print('pairs sample',pairs[:8],len(pairs)); print('bounds',[ (pairs[i][-1],float(p.bounds[0][i]),float(p.bounds[1][i])) for i in range(8)])
    by={}
    for i,q in enumerate(pairs): by.setdefault(q[0],{})[q[-1]]=float(x[i])
    _,aux=p.objective_function_aux(jax.numpy.asarray(x))
    print(c,r['best'],{k:(np.asarray(v).shape) for k,v in aux['power_values'].items()} if c=='c1' else '')
    for n,d in by.items():
        if d.get('mass',1e9)<0.1:
            t=d.get('tuning'); off=None if t is None else (t+90)%180-90
            print('  ',n,{k:(round(v,6) if k!='mass' else round(v,4)) for k,v in d.items()},'tuning_off_res',None if off is None else round(off,5))
    nm=sum(1 for d in by.values() if 'mass' in d); print('   masses total',nm,'light',sum(1 for d in by.values() if d.get('mass',1e9)<0.1),'at200',sum(1 for d in by.values() if d.get('mass',0)>199))
