"""Verify retained route jobs and score each final vector on the independent stock evaluator."""

import hashlib
import json
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import CAMPAIGN_DATA
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).parent
TASKS = (("leonardo", "c2", "65983552"), ("galvani", "c8", "3191144"), ("ferranti", "c9", "528747"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(leaf, job):
    r = read(leaf / "result.json")
    t = read(leaf / "terminal.json")
    s = read(leaf / "control/spec.json")
    i = read(leaf / "identity.json")
    assert t["job_id"] == r["job_id"] == i["job_id"] == job
    assert t["source_sha256"] == s["source_sha256"] == r["source_sha"]
    assert t["cluster"] == s["cluster"] == r["cluster"]
    assert t["state"] == "COMPLETED" and t["exit_code"] == "0:0"
    assert t["result_sha256"] == sha(leaf / "result.json")
    for item in (leaf / "SHA256SUMS").read_text().splitlines():
        digest, member = item.split()
        assert sha(leaf / member) == digest
    return r


def measure(problem, vector, fast_loss=None):
    if vector is None:
        return None
    x = np.asarray(vector, dtype=np.float64)
    geometry = np.asarray(problem.bounds)
    assert np.isfinite(x).all() and (geometry[0] <= x).all() and (geometry[1] >= x).all()
    loss, aux = problem.objective_function_aux(jnp.asarray(x))
    hard = np.asarray(aux["power_values"]["hard"]).ravel()
    assert np.isfinite(loss) and np.isfinite(hard).all()
    return dict(loss=float(loss), feasible=bool(aux["is_feasible"]), fast_loss=fast_loss,
                hard_share=(hard / max(hard.sum(), np.finfo(float).tiny)).tolist(), design=vector)


def main():
    from dfbench.problems import UIFOProblem

    jax.config.update("jax_enable_x64", True)
    source = CAMPAIGN_DATA / "an1-20261201/points-r4.jsonl"
    archive = list(map(json.loads, source.read_bytes().splitlines()))
    panel = []
    for cluster, case, job in TASKS:
        leaf = HERE / cluster
        row = verify(leaf, job)
        cfg = read(leaf / f"{case}.json")
        assert row["inputs_sha"] == sha(leaf / f"{case}.json") and row["seed"] == cfg["topology_seed"]
        assert row["case"] == case and row["arms"] == ["original", "alternate"] and len(row["designs"]) == 12
        p = UIFOProblem(size=3, topology_seed=row["seed"])
        assert p.topology_string == cfg["topology"]
        stock = [measure(p, v, f) for v, f in zip(row["designs"], row["curve"][-1]["feasible_loss"], strict=True)]
        anchor = min((v for v in archive if v["topology_seed"] == row["seed"] and v["kind"] == "final"),
                     key=lambda v: v["loss"])
        retained = measure(p, anchor["x"], anchor["loss"])
        assert retained["feasible"] and abs(retained["loss"] - anchor["loss"]) <= 1e-4
        winner = {}
        for arm, start in (("original", 0), ("alternate", 6)):
            feasible = [v for v in stock[start:start+6] if v is not None and v["feasible"]]
            v = min(feasible, key=lambda a: a["loss"], default=None)
            if v:
                v["delta_vs_retained"] = v["loss"] - retained["loss"]
                v["power_share_overlap_with_retained"] = float(np.minimum(v["hard_share"], retained["hard_share"]).sum())
            winner[arm] = v
        both = all(v is not None for v in winner.values())
        delta = winner["alternate"]["loss"] - winner["original"]["loss"] if both else None
        panel.append(dict(case=case, cluster=cluster, job=job, steps=row["steps"], retained=retained,
                          arms=winner, rows=stock, delta=delta,
                          full_advance_vote=row["steps"] == 2500 and delta is not None and delta <= -.03))
        print(case, row["steps"], delta, {k: v["loss"] if v else None for k, v in winner.items()}, flush=True)
    full = all(r["steps"] == 2500 for r in panel)
    deep = any(v and v["delta_vs_retained"] <= -.03 for r in panel for v in r["arms"].values())
    write_json_durable_no_clobber(HERE / "readout.json",
        dict(panel=panel, complete_horizon=full, advance=full and sum(r["full_advance_vote"] for r in panel) >= 2,
             deeper_endpoint=deep, archive_sha256=sha(source)))


if __name__ == "__main__":
    main()
