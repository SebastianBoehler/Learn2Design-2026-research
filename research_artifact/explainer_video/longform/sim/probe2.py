import json, time, inspect
import jax; jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp, numpy as np
from dfbench.problems import UIFOProblem
d=json.load(open('/workspace/artifacts/r3diag-cache/w6-c5-N.json'))
p=UIFOProblem(size=3, topology_seed=d['topology_seed'])
print(p.topology_string)
print(inspect.signature(p.objective_function))
x=jnp.array(d['best_bounded'])
f=jax.jit(p.objective_function_aux)
t=time.time(); l,aux=f(x); l=float(l); print('loss',l,'first',time.time()-t, flush=True)
print({k:(float(v) if np.ndim(v)==0 else np.shape(v)) for k,v in aux.items() if k!='power_values'})
t=time.time(); l,aux=f(x); jax.block_until_ready(l); print('2nd',time.time()-t)
fv=jax.jit(jax.vmap(p.objective_function))
X=jnp.stack([x]*8)
t=time.time(); r=fv(X); jax.block_until_ready(r); print('vmap8 first',time.time()-t)
t=time.time(); r=fv(X); jax.block_until_ready(r); print('vmap8 2nd',time.time()-t, r[:2])
print(p.optimization_pairs[:5]); print(len(p.optimization_pairs))
print(np.array(p.bounds)[:, :5])
