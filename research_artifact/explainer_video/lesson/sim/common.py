"""Local CPU re-evaluation of the public dfbench UIFOProblem (no cloud, no Codabench)."""
import json, time
import jax; jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp, numpy as np
from dfbench.problems import UIFOProblem
R = '/workspace/artifacts/r3diag-cache/'
def load(i): return json.load(open(R + i + '.json'))
class Prob:
    def __init__(self, run_id):
        self.d = load(run_id)
        self.p = UIFOProblem(size=3, topology_seed=self.d['topology_seed'])
        B = np.array(self.p.bounds); self.lo, self.hi = B[0], B[1]
        self.x0 = np.array(self.d['best_bounded'], dtype=np.float64)
        self.pairs = self.p.optimization_pairs
        self.f = jax.jit(self.p.objective_function_aux)
    def ev(self, x):
        t = time.time(); l, a = self.f(jnp.array(x))
        return dict(loss=float(l), sens=float(a['sensitivity_loss']), pen=float(a['penalty']),
                    feas=bool(float(a['is_feasible']) > 0.5), t=round(time.time() - t, 1))
    def idx(self, comp, prop):
        return [i for i, q in enumerate(self.pairs) if q[0] == comp and prop in str(q[1])]
