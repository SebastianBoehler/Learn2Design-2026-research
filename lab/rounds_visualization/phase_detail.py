"""Refine the bounded diagnostic phase slice, preserving every measured point."""
import hashlib
import json
from pathlib import Path

import jax.numpy as jnp
import numpy as np

from .pilot import OUT, make_objective


def main():
    path=OUT/'phase-detail.json'
    raw=OUT/'phase-detail.jsonl'
    if path.exists() or raw.exists():
        raise FileExistsError('retained phase detail already exists')
    probe=json.loads((OUT/'phase-probe.json').read_text())
    obj,meta=make_objective(600,probe['indices'])
    bounds=np.asarray(obj.bounds)
    centers=np.asarray(obj.fixed)[probe['indices']]
    starts=np.clip(centers-90,bounds[0],bounds[1]-180)
    axes=[np.unique(np.r_[np.linspace(start,start+180,17,endpoint=False),center])
          for start,center in zip(starts,centers)]
    if any(np.any(a<bounds[0,i]) or np.any(a>bounds[1,i]) for i,a in enumerate(axes)):
        raise ValueError('phase detail leaves physical bounds')
    identity=dict(scope='measured phase slice; no optimizer trajectories',donor=meta,
        indices=probe['indices'],pairs=[list(p) for p in obj.optimization_pairs],
        bounds=bounds.tolist(),axes=[a.tolist() for a in axes],
        fixed_sha256=hashlib.sha256(np.asarray(obj.fixed).tobytes()).hexdigest(),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        periodicity=probe['periodicity'])
    if identity['fixed_sha256']!=probe['fixed_sha256']:
        raise ValueError('probe fixed design differs')
    obj.warmup_value_aux()
    rows=[]
    with raw.open('x') as stream:
        stream.write(json.dumps(dict(kind='identity',**identity))+'\n')
        obj.start_logging()
        status='failed'
        try:
            for y in axes[1]:
                for x in axes[0]:
                    if obj.budget_exceeded:
                        raise TimeoutError('phase detail exceeded local budget')
                    value,aux=obj.value_aux(jnp.asarray([x,y]))
                    loss=float(value)
                    row=dict(x=float(x),y=float(y),loss=loss if np.isfinite(loss) else None,
                             feasible=bool(aux['is_feasible']))
                    rows.append(row)
                    stream.write(json.dumps(dict(kind='evaluated',seconds=float(obj.time_elapsed),**row),allow_nan=False)+'\n')
                    stream.flush()
                print(f'phase detail {len(rows)}/{len(axes[0])*len(axes[1])}',flush=True)
            status='complete'
        finally:
            stream.write(json.dumps(dict(kind='terminal',status=status,points=len(rows),seconds=float(obj.time_elapsed)))+'\n')
    result=dict(**identity,points=rows,seconds=float(obj.time_elapsed))
    path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(path,flush=True)


if __name__=='__main__':
    main()
