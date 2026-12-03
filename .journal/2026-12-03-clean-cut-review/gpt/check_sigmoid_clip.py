"""Isolate clipping of c9's frozen physical template with zero optimizer update."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from scipy.special import expit,logit

ARCHIVE = Path(".journal/2026-12-02-deeper-search/overnight/blind/result-c9.json")
jax.config.update("jax_enable_x64", True)

if __name__=="__main__":
    began=time.monotonic()
    r=json.loads(ARCHIVE.read_bytes())
    with redirect_stdout(sys.stderr):
        p=UIFOProblem(size=3,topology_seed=r["seed"])
    lb,ub=np.asarray(p.bounds)
    x=np.asarray(r["start"]["design"])
    idx={tuple(pair):i for i,pair in enumerate(p.optimization_pairs)
         if not isinstance(pair[0],(list,tuple))}
    db,ph=[idx["boundary01",v] for v in ("db","angle")]
    x[[db,ph]] = [10.-1e-6,90.]
    unbounded=logit(np.clip((x-lb)/(ub-lb),1e-9,1-1e-9))
    before = lb+(ub-lb)*expit(unbounded)
    after = lb+(ub-lb)*expit(np.clip(unbounded,-14,14))
    refl = np.array([pair[-1]=="reflectivity" for pair in p.optimization_pairs])
    hold_roles = {"physical_template":x,"representability_1e-9":before,"all_z_clipped14":after,
                  "clip_only_reflectivity":np.where(refl,after,before),
                  "clip_only_non_reflectivity":np.where(refl,before,after)}
    out={}
    for name,v in hold_roles.items():
        _,aux=p.objective_function_aux(jnp.asarray(v))
        out[name]={"loss":float(aux["sensitivity_loss"]),"feasible":bool(aux["is_feasible"]),
                   "caps":{k:float(w.max()) for k,w in aux["power_values"].items()}}
    print(json.dumps({"seconds":time.monotonic()-began,"states":out},indent=2))
