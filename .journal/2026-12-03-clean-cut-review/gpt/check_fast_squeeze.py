"""Test whether the frozen fastsim3 kernel propagates a known stock squeeze response."""
from contextlib import redirect_stdout
import hashlib
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem

FROZEN = Path(".journal/day-review-20261011/fastsim3").resolve()
sys.path.insert(0,str(FROZEN))
from fastobj import install_fast_core

jax.config.update("jax_enable_x64", True)

if __name__=="__main__":
    start = time.monotonic()
    pth=Path(".journal/2026-12-02-deeper-search/overnight/blind/result-c9.json")
    raw=pth.read_bytes()
    receipt=json.loads(raw)
    with redirect_stdout(sys.stderr):
        p=UIFOProblem(size=3,topology_seed=receipt["seed"])
    pairs={tuple(v):i for i,v in enumerate(p.optimization_pairs)
           if not isinstance(v[0],(list,tuple))}
    db,ph=[pairs["boundary01",v] for v in ("db","angle")]
    x0=np.asarray(receipt["start"]["design"])
    cases=[]
    for level,angle in [(0.,0.),(10.,90.),(10.,0.)]:
        x=x0.copy()
        x[[db,ph]]=[level,angle]
        cases.append(jnp.asarray(x))
    def eval_now(cases):
        out=[]
        for x in cases:
            _,aux=p.objective_function_aux(x)
            out.append({"score":float(aux["sensitivity_loss"]),"feasible":bool(aux["is_feasible"]),
                        "caps":{k:float(v.max()) for k,v in aux["power_values"].items()}})
        return out
    stock=eval_now(cases)
    info=install_fast_core(p,kind="root")
    fast=eval_now(cases)
    print(json.dumps({"frozen_fastobj_source_sha":hashlib.sha256((FROZEN/"fastobj.py").read_bytes()).hexdigest(),
                      "frozen_fastsim2_source_sha":hashlib.sha256((FROZEN/"vendor/fastsim/v2/fastsim2.py").read_bytes()).hexdigest(),
                      "case_sha":hashlib.sha256(raw).hexdigest(),
                      "stock":stock,"frozen_fastsim3":fast,"info":info,"seconds":time.monotonic()-start},indent=2))
