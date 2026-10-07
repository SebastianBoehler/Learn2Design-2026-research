import json, time, sys
import jax; jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
from dfbench.problems import UIFOProblem
d=json.load(open('/workspace/artifacts/r3diag-cache/w6-c5-N.json'))
t=time.time()
p=UIFOProblem(size=3, topology_seed=d['topology_seed'])
print('n_params', p.n_params if hasattr(p,'n_params') else None, 'build', time.time()-t, flush=True)
x=jnp.array(d['best_bounded'])
print([a for a in dir(p) if not a.startswith('__')][:80])
