"""Stock-rescore the independently logged route-interpolation screen."""

import json
from pathlib import Path
import sys

import jax
from dfbench.problems import UIFOProblem
from lab.agentkit.paths import CAMPAIGN_DATA
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent/"routes"))
from score_routes import measure, read, sha, verify  # noqa: E402

TASKS = (("leonardo","c2","65988778"), ("galvani","c8","3191579"), ("ferranti","c9","529483"))


def best(rows):
    return min((v for v in rows if v and v["feasible"]), key=lambda x:x["loss"], default=None)


def main():
    jax.config.update("jax_enable_x64", True)
    source = CAMPAIGN_DATA/"an1-20261201/points-r4.jsonl"
    archive = {r["label"]:r for r in map(json.loads,source.read_bytes().splitlines())}
    panel = []
    for cluster,case,job in TASKS:
        leaf = HERE/cluster
        run = verify(leaf,job)
        cfg = read(leaf/f"{case}.json")
        assert run["inputs_sha"] == sha(leaf/f"{case}.json") and run["case"] == case
        assert run["seed"] == cfg["topology_seed"] and cfg["source_sha256"]["points"] == sha(source)
        assert tuple(run["arms"]) == ("original","alternate") and len(run["designs"])==12
        problem = UIFOProblem(size=3,topology_seed=run["seed"])
        assert problem.topology_string == cfg["topology"]
        stock = [measure(problem,v,l) for v,l in zip(run["designs"],run["curve"][-1]["feasible_loss"],strict=True)]
        parents = [measure(problem,archive[p["label"]]["x"],p["loss"]) for p in cfg["parents"]]
        assert all(p["feasible"] and abs(p["loss"]-p["fast_loss"])<=1e-4 for p in parents)
        reference=min(p["loss"] for p in parents)
        control=best(stock[:6])
        alternate=best(stock[6:])
        delta=alternate["loss"]-reference if alternate else None
        control_delta=alternate["loss"]-control["loss"] if alternate and control else None
        wins=run["steps"]==350 and delta is not None and control_delta is not None and max(delta,control_delta)<=-.03
        panel.append(dict(case=case,cluster=cluster,job=job,steps=run["steps"],control=control,
                          alternate=alternate,parents=parents,stock=stock,delta_vs_retained=delta,
                          delta_vs_control=control_delta,vote=wins))
        print(case,run["steps"],delta,control_delta,flush=True)
    full=all(p["steps"]==350 for p in panel)
    write_json_durable_no_clobber(HERE/"readout.json",dict(panel=panel,advance=full and sum(p["vote"] for p in panel)>=2,
                                  any_deeper_candidate=any(p["delta_vs_retained"] is not None and
                                  p["delta_vs_retained"]<=-.03 for p in panel)))


if __name__=="__main__":
    main()
