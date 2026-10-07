import json, time, resource, sys
import jax; jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp, numpy as np
from dfbench.problems import UIFOProblem, ConstrainedVoyagerProblem
which=sys.argv[1]
if which=='uifo':
    d=json.load(open('/workspace/artifacts/r3diag-cache/w6-c5-N.json'))
    p=UIFOProblem(size=3, topology_seed=d['topology_seed']); x=jnp.array(d['best_bounded'])
else:
    p=ConstrainedVoyagerProblem(); print('n',p.n_params, flush=True)
    x=None
    for a in ['initial_params','default_params','voyager_params','reference_params']:
        if hasattr(p,a): print('has',a)
    print([a for a in dir(p) if not a.startswith('__')])
f=jax.jit(p.objective_function)
if x is None:
    b=np.array(p.bounds); x=jnp.array((b[0]+b[1])/2)
for i in range(4):
    t=time.time(); l=float(f(x*(1+1e-6*i))); print(i,'loss',l,'t',round(time.time()-t,2),'maxrss GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6, flush=True)
