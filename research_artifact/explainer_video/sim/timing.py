import json, time, sys
import jax; jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp, numpy as np
from dfbench.problems import UIFOProblem
R='/workspace/artifacts/r3diag-cache/'
ids=['w5-c4-N','w8-c4-N.s1','w4-c4-sqzloose','w1-c4-N']
ds={i:json.load(open(R+i+'.json')) for i in ids}
p=UIFOProblem(size=3, topology_seed=ds[ids[0]]['topology_seed'])
print('nparams', len(p.bounds[0]))
faux=jax.jit(p.objective_function_aux)
for i in ids:
    x=np.array(ds[i]['best_bounded']); t=time.time(); l,a=faux(jnp.array(x)); l=float(l)
    print(i, 'retained', ds[i]['best_feasible_loss'], 'reeval', l, 'feas', float(a['is_feasible']), 't', round(time.time()-t,1), flush=True)
vf=jax.jit(jax.vmap(p.objective_function_aux))
X=np.stack([np.array(ds[i]['best_bounded']) for i in ids]*2)
t=time.time(); l,a=vf(jnp.array(X)); print('vmap8 first', np.array(l), round(time.time()-t,1), flush=True)
t=time.time(); l,a=vf(jnp.array(X)); print('vmap8 second', round(time.time()-t,1), flush=True)
