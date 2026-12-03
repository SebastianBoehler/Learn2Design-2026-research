"""Verify the frozen pilot and independently stock-score all measured winners."""

import hashlib
import json
from pathlib import Path

import jax
import jax.numpy as jnp
from dfbench.problems import UIFOProblem

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber


HERE=Path(__file__).parent


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    jax.config.update("jax_enable_x64",True)
    cases={}
    for name in ("c2","c8","c9"):
        cfg=read(HERE/f"{name}.json")
        result=read(HERE/f"{name}-result.json")
        assert result["input_sha256"]==sha(HERE/f"{name}.json")
        assert result["source_sha256"]==sha(HERE/"run_fit.py")
        p=UIFOProblem(size=3,topology_seed=cfg["seed"])
        assert p.topology_string==cfg["topology"]
        completed=[]
        for block in result["blocks"]:
            summary=dict(status=block["status"],power=block["power"],setup_calls=len(block["setup"]))
            if block["status"]=="complete":
                assert len(block["setup"])==17
                scores={}
                for arm,values in block["arms"].items():
                    assert len(values["probes"])==64
                    loss,aux=p.objective_function_aux(jnp.asarray(values["design"]))
                    assert bool(aux["is_feasible"]) and abs(float(loss)-values["best"]["loss"])<=1e-4
                    scores[arm]=float(loss)
                gain=min(scores["sequential"],scores["stock"])-scores["joint"]
                summary.update(radius=block["radius"],scores=scores,joint_gain=gain,passes=gain>=.03)
            completed.append(summary)
        assert [x["power"] for x in completed]==[1.,.99]
        cases[name]=completed
        print(name, completed, flush=True)
    full=all(a[0]["status"]=="complete" for a in cases.values())
    write_json_durable_no_clobber(HERE/"readout.json",
        dict(cases=cases,full_nominal_panel=full,advance=full and sum(a[0]["passes"] for a in cases.values())>=2))


if __name__=="__main__":
    main()
