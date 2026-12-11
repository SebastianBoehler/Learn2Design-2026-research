"""Try tuning-sign variants on the reflected placement of a donor; print losses."""
import sys, json, itertools; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np, jax
jax.config.update("jax_enable_x64", True)
from dfbench import Objective
from dfbench.problems import UIFOProblem
from lab.valley.starts import placements, transfer, FUSED, load_pool
pool,_=load_pool(FUSED/'data/assets/lib-v6.json',48)
entry=pool[int(sys.argv[1]) if len(sys.argv)>1 else 0]
T=entry['topology']; placed,mir,turns=[p for p in placements(T) if p[1] and p[2]==0][0]
obj=Objective(UIFOProblem(size=3, topology=placed), verbose=0); obj.set_space_mode(unbounded=False)
pairs=obj.optimization_pairs; b=np.asarray(obj.bounds)
x0=transfer(entry['kv'],pairs,b,mir,turns)
def grp(p):
    if not isinstance(p[0],str): return None
    n,q=p
    if q=='tuning':
        if n.startswith('center'): return 'bs'
        if n[:2] in ('ml','mr'): return 'lr'
        if n[:2] in ('mt','mb'): return 'tb'
    if q in ('angle','phase'): return 'ang'
    return None
G=np.array([grp(p) for p in pairs],dtype=object)
print(T,placed,{g:int((G==g).sum()) for g in ('bs','lr','tb','ang')})
X=[];names=[]
for combo in itertools.product([0,1],repeat=4):
    x=x0.copy()
    for flag,g in zip(combo,('bs','lr','tb','ang')):
        if flag: x[G==g]*=-1
    X.append(np.clip(x,b[0],b[1])); names.append(combo)
obj.start_logging()
L=[]
for i in range(0,16,4):
    L+=list(np.asarray(obj.vmap_value_and_grad_aux(np.stack(X[i:i+4]))[0]))
for n,l in zip(names,L): print(dict(zip(('bs','lr','tb','ang'),n)),round(float(l),6),flush=True)
print('donor loss',entry['loss'])
