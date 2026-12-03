"""Verify retained replay artifacts and stock-rescore finalists from the exposed checkpoint."""

import hashlib
import json
from pathlib import Path
import sys

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE=Path(__file__).parent.resolve()
SHADOW=HERE.parent/"2026-12-02-deeper-search/overnight/protected-selection/f4-c1-slate.json"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    job=HERE/"leonardo"
    terminal=read(job/"terminal.json")
    spec=read(job/"control/spec.json")
    result=read(job/"result.json")
    assert terminal["job_id"]==result["job_id"]=="66035526"
    assert terminal["state"]=="COMPLETED" and terminal["exit_code"]=="0:0"
    assert terminal["result_sha256"]==sha(job/"result.json")
    assert terminal["source_sha256"]==result["source_sha"]==spec["source_sha256"]
    assert result["checkpoint_sha256"]==sha(job/"checkpoint.npz")
    summary=dict(job_id=result["job_id"],status=result["status"])
    if result["status"]=="completed" and result["valid"]:
        assert result["finite_gradients"]
        assert all(m["same_feasibility"] and m["max_feasible_delta"]<=.001
                   for pair in result["parity"].values() for m in pair.values())
        for arm,h in result["hashes"].items():
            assert sha(job/f"{arm}-complete.npz")==h
        jax.config.update("jax_enable_x64",True)
        p=UIFOProblem(size=3,topology_seed=result["seed"])
        assert p.topology_string==result["topology"]
        shadow=read(SHADOW)
        assert shadow["checkpoint_sha256"]==result["checkpoint_sha256"]
        losses=result["canonical"]
        with np.load(job/"canonical-complete.npz",allow_pickle=False) as rec:
            logits=rec["best_logits"]
        upper_lower=np.asarray(p.bounds)
        from scipy.special import expit
        bounded=upper_lower[0]+(upper_lower[1]-upper_lower[0])*expit(logits)
        pools=dict(audition=result["audition"],slope=result["slope"],shadow=shadow["ids"],
                   protected=shadow["protected"],challengers=shadow["ids"][12:],all=list(range(128)),
                   rejects=sorted(set(range(128))-set(result["audition"])))
        finalists={name:min((i for i in ids if losses[i] is not None),key=lambda i:losses[i],default=None)
                   for name,ids in pools.items()}
        rescored={}
        for i in set(finalists.values())-{None}:
            stock,aux=p.objective_function_aux(jnp.asarray(bounded[i]))
            rescored[i]=dict(row=i,fast=losses[i],stock=float(stock),feasible=bool(aux["is_feasible"]))
        summary.update(parity=result["parity"],
                       finalists={k:rescored.get(i) for k,i in finalists.items()})
    write_json_durable_no_clobber(HERE/"replay-readout.json",summary)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
