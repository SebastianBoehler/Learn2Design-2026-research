"""Measure one legal mirror-tuning period without inventing optimizer paths."""
import hashlib
import json

import jax.numpy as jnp
import numpy as np

from .pilot import OUT, make_objective
from .slice_objective import SliceObjective


def main():
    path=OUT/'phase-probe.json'
    if path.exists():
        raise FileExistsError(path)
    obj,meta=make_objective(240)
    obj.warmup_value_and_grad_aux()
    obj.objective.warmup_value_aux()
    obj.start_logging()
    loss,gradient,aux=obj.objective.value_and_grad_aux(obj.fixed)
    if not bool(aux['is_feasible']) or abs(float(loss)-meta['saved_loss'])>1e-5:
        raise ValueError('donor does not reproduce')
    candidates=[i for i,p in enumerate(obj.objective.optimization_pairs)
                if len(p)==2 and p[1]=='tuning']
    indices=sorted(candidates,key=lambda i:-abs(float(gradient[i])))[:2]
    probe=SliceObjective(obj.objective,obj.fixed,indices)
    centers=np.asarray(obj.fixed)[indices]
    bounds=np.asarray(probe.bounds)
    # Reflection tuning repeats after 180 degrees. Do not duplicate the final
    # periodic endpoint, and keep the entire interval inside physical bounds.
    starts=np.clip(centers-90,bounds[0],bounds[1]-180)
    axes=[np.unique(np.r_[np.linspace(start,start+180,5,endpoint=False),center])
          for start,center in zip(starts,centers)]
    if any(np.any(a<bounds[0,i]) or np.any(a>bounds[1,i]) for i,a in enumerate(axes)):
        raise ValueError('probe leaves physical bounds')
    rows=[]
    print('Legal phase axes',indices,probe.optimization_pairs,flush=True)
    for y in axes[1]:
        for x in axes[0]:
            if probe.budget_exceeded:
                raise TimeoutError('phase probe exhausted its local budget')
            value,extra=probe.value_aux(jnp.asarray([x,y]))
            v=float(value)
            rows.append(dict(x=float(x),y=float(y),loss=v if np.isfinite(v) else None,
                             feasible=bool(extra['is_feasible'])))
        print('phase points',len(rows),flush=True)
    result=dict(scope='local diagnostic slice; no optimizer trajectories on these axes',
        donor=meta,fixed_sha256=hashlib.sha256(np.asarray(obj.fixed).tobytes()).hexdigest(),
        indices=indices,pairs=[list(p) for p in probe.optimization_pairs],
        bounds=bounds.tolist(),axes=[a.tolist() for a in axes],points=rows,
        seconds=float(probe.time_elapsed),
        axis_selection='largest absolute tuning gradients at the saved donor',
        periodicity='180-degree mirror reflection tuning; repeated periods are not distinct basins')
    path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(path,flush=True)


if __name__=='__main__':
    main()
