"""Blind local fit of two arm phase coordinates at fixed power."""
import hashlib
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE=Path(__file__).parent.resolve()
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/".journal/2026-12-02-deeper-search/overnight/blind"))
from run import make_probe, roles  # noqa: E402

BASIS=np.array([[1.,1.],[1.,-1.]])/np.sqrt(2.)
AXES=np.eye(2)
RADII=(1e-7,1e-6,1e-5,1e-4)


def fit_block(problem, start, indices, power):
    p=make_probe(problem)
    bounds=np.asarray(problem.bounds)
    start=start.copy()
    lasers=[i for i,pair in enumerate(problem.optimization_pairs)
            if isinstance(pair[-1],str) and pair[-1]=="power"]
    start[lasers]*=power
    calls=[]
    def measure(z,stage):
        x=start.copy()
        x[indices]+=BASIS @ z
        if np.any(x<bounds[0]) or np.any(x>bounds[1]):
            raise ValueError("untranslated out-of-bounds proposal")
        loss,feasible,cap,signal,ratio=p(jnp.asarray(x))
        largest={k:float(np.max(v)) for k,v in cap.items()}
        ratio=np.asarray(ratio).ravel()
        signal=np.asarray(signal)
        assert np.isfinite(ratio).all() and np.isfinite(signal).all() and np.isfinite(loss)
        flag=bool(feasible)
        assert flag==all(largest[k]<=limit for k,limit in problem.power_thresholds.items())
        value=dict(z=z.tolist(),loss=float(loss),feasible=flag,cap=largest,ratio=ratio.tolist(),stage=stage)
        calls.append(value)
        return value,signal
    center,signal=measure(np.zeros(2),"setup")
    if not center["feasible"]:
        return dict(status="infeasible start",power=power,setup=calls)
    norm=max(float(np.linalg.norm(signal)),np.finfo(float).tiny)
    valid=[]
    for r in RADII:
        obs=[measure(r*sign*axis,"setup") for axis in AXES for sign in (-1,1)]
        if all(v["feasible"] and np.linalg.norm(s-signal)/norm<=.25 for v,s in obs):
            valid.append(r)
    setup=calls.copy()
    if not valid:
        return dict(status="no eligible radius",power=power,setup=setup)
    radius=max(valid)
    target=np.asarray(center["ratio"])-.02
    def objective(v):
        return float(np.sum(np.maximum(0.,np.asarray(v["ratio"])-target)**2))
    def probe(offset,at,label):
        z=at+offset
        physical=start[indices]+BASIS@z
        if np.any(physical<bounds[0,indices]) or np.any(physical>bounds[1,indices]):
            z=at.copy()
        v,_=measure(z,label)
        return v
    def best_of(rows, merit):
        return min((v for v in rows if v["feasible"]),key=merit,default=None)
    arms={}
    for mode in ("joint","sequential","stock"):
        calls=[]
        current=center
        for step in range(8):
            z=np.asarray(current["z"])
            if mode=="stock":
                diag=np.array([1.,(-1.)**step])/np.sqrt(2.)
                proposals=[probe(sign*radius*direction,z,mode)
                           for direction in (*AXES,diag) for sign in (-1,1)]
                criterion=lambda a:a["loss"]
            else:
                h=.25*radius
                jac=[]
                for axis in AXES:
                    lo=probe(-h*axis,z,mode)
                    hi=probe(h*axis,z,mode)
                    jac.append((np.asarray(hi["ratio"])-np.asarray(lo["ratio"]))/(2*h))
                jac=np.column_stack(jac)
                active=[0,1] if mode=="joint" else [step%2]
                residual=np.asarray(current["ratio"])-target
                matrix=jac[:,active]
                norm_sq=float(np.linalg.norm(matrix,ord=2)**2)
                if norm_sq and np.any(residual>0):
                    used=matrix[residual>0]
                    correction=np.linalg.solve(used.T@used+.01*norm_sq*np.eye(len(active)),
                                               -used.T@residual[residual>0])
                else:
                    correction=np.zeros(len(active))
                move=np.zeros(2)
                move[active]=correction*min(1.,radius/max(np.linalg.norm(correction),np.finfo(float).tiny))
                proposals=[probe(s*move,z,mode) for s in (1.,.5)]
                criterion=objective
            choice=best_of(proposals,criterion)
            if choice and criterion(choice)<criterion(current):
                current=choice
        current=best_of([center,*calls],lambda a:a["loss"])
        for fac in (1.,.5,.25,.125):
            at=np.asarray(current["z"])
            proposals=[probe(sign*radius*fac*axis,at,"polish") for axis in AXES for sign in (-1,1)]
            current=best_of([current,*proposals],lambda a:a["loss"])
        assert len(calls)==64
        x=start.copy()
        x[indices]+=BASIS@np.asarray(current["z"])
        arms[mode]=dict(best=current,design=x.tolist(),residual=objective(current),probes=calls)
    return dict(status="complete",power=power,radius=radius,setup=setup,arms=arms)


if __name__=="__main__":
    jax.config.update("jax_enable_x64",True)
    case=sys.argv[1]
    raw=(HERE.parent/"optical"/f"{case}.json").read_bytes()
    item=json.loads(raw)
    problem=UIFOProblem(size=3,topology_seed=item["seed"])
    assert problem.topology_string==item["topology"]
    pairs={tuple(p):i for i,p in enumerate(problem.optimization_pairs) if isinstance(p[-1],str)}
    indices=[pairs[(n,"tuning")] for n in roles(item["template"])["etm"]]
    started=time.monotonic()
    blocks=[]
    for power in (1.,.99):
        blocks.append(fit_block(problem,np.asarray(item["start"]),indices,power))
        print(case,power,blocks[-1]["status"],flush=True)
    write_json_durable_no_clobber(HERE/f"{case}-result.json",dict(case=case,blocks=blocks,
        input_sha256=hashlib.sha256(raw).hexdigest(),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),seconds=time.monotonic()-started))
