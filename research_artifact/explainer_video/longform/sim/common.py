import json, time
import jax; jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp, numpy as np
from dfbench.problems import UIFOProblem
SRC='/workspace/artifacts/r3diag-cache/w6-c5-N.json'
d=json.load(open(SRC))
p=UIFOProblem(size=3, topology_seed=d['topology_seed'])
X0=np.array(d['best_bounded'],dtype=np.float64)
B=np.array(p.bounds)
LO,HI=B[0],B[1]
PAIRS=p.optimization_pairs
def prop(i):
    try: return p._property_name_from_optimization_pair(PAIRS[i])
    except Exception: return str(PAIRS[i])
PROPS=[prop(i) for i in range(len(X0))]
faux=jax.jit(p.objective_function_aux)
def ev(x):
    l,a=faux(jnp.array(x))
    return dict(loss=float(l), sens=float(a['sensitivity_loss']), pen=float(a['penalty']), feas=bool(a['is_feasible']>0.5))
