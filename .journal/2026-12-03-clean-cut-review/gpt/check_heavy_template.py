"""Measure an in-bandwidth mass-axis scan on the two known-heavy templates."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem

DATA=Path('.journal/2026-12-02-deeper-search/overnight/blind')
jax.config.update('jax_enable_x64', True)

for case in sys.argv[1:] or ('c9','c2'):
    r=json.loads((DATA/f'result-{case}.json').read_bytes())
    with redirect_stdout(sys.stderr):
        p=UIFOProblem(size=3,topology_seed=r['seed'])
    x=np.asarray(r['start']['design']); im=np.array([p[-1]=='mass' if isinstance(p[-1],str) else False for p in p.optimization_pairs])
    assert np.all(x[im]==200.)
    out={}
    for value in (200.,199.,198.,100.,1.,.01):
        _,a=p.objective_function_aux(jnp.asarray(np.where(im,value,x)))
        out[value]={'loss':float(a['sensitivity_loss']),'is_feasible':bool(a['is_feasible'])}
    print(json.dumps({'case':case,'masses':int(im.sum()),'angles_and_powers_fixed':out}),flush=True)
