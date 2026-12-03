"""Verify the frozen blind panel and independently stock-score its best vectors."""

import hashlib
import argparse
import json
from pathlib import Path
import time

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import CAMPAIGN_DATA
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).parent
CASES = ("c2", "c8", "c9")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def feasible_score(problem, vector, prior):
    z = np.asarray(vector, dtype=np.float64)
    lower, upper = np.asarray(problem.bounds)
    if np.any(z < lower) or np.any(z > upper):
        raise ValueError("verified vector out of bounds")
    loss, aux = problem.objective_function_aux(jnp.asarray(z))
    powers = {k: float(np.max(v)) for k, v in aux["power_values"].items()}
    assert bool(aux["is_feasible"]) and abs(float(loss) - prior) <= 1e-4
    return dict(loss=float(loss), feasible=True, power_max=powers, design=vector)


def check(case, atlas, recovery=False):
    from dfbench.problems import UIFOProblem

    suffix = "-recovery" if recovery else ""
    r = read(HERE / f"result-{case}{suffix}.json")
    assert r["case"] == case and r["input_sha256"] == sha(HERE / f"input-{case}.json")
    assert r["source_sha256"] == sha(HERE / "run.py")
    source = read(HERE / f"input-{case}.json")
    assert r["seed"] == source["row"]["topology_seed"]
    assert r["setup_probes"] == 2 and r["start"]["feasible"]
    if recovery:
        assert case == "c8" and r["recovery_sha256"] == sha(HERE / "recover_c8.py")
        calibration = HERE / "c8-cap-debug.json"
        assert r["calibration_sha256"] == sha(calibration)
        cal = read(calibration)
        assert r["calibration_probes"] == 2 + len(cal["rows"])
        expect = max((x for x in cal["rows"] if x["feasible"] and x["multiplier"] > 0
                      and max(v / cal["caps"][k] for k, v in x["power_max"].items()) <= .999),
                     key=lambda x: x["multiplier"])
        assert expect == r["selected_setup"] and abs(expect["loss"] - r["start"]["loss"]) <= 1e-4
    problem = UIFOProblem(size=3, topology_seed=r["seed"])
    assert problem.topology_string == source["topology"]
    arm_results = {}
    for treatment in ("guided", "control"):
        arm = r["arms"][treatment]
        assert len(arm["search"]) == 64 and len(arm["polish"]) == 24 and arm["probes"] == 176
        feasible = [x for x in [r["start"], *arm["search"], *arm["polish"]] if x["feasible"]]
        assert arm["best"]["loss"] == min(x["loss"] for x in feasible)
        best = arm["best"]
        arm_results[treatment] = dict(feasible_score(problem, best["design"], best["loss"]),
                                      search_end=arm["choice"]["loss"], probes=arm["probes"])
    anchor = min((x for x in atlas if x["topology_seed"] == r["seed"] and x["kind"] == "final"),
                 key=lambda x: x["loss"])
    anchor_score = feasible_score(problem, anchor["x"], anchor["loss"])["loss"]
    da = arm_results["guided"]["loss"] - arm_results["control"]["loss"]
    for arm in arm_results.values():
        arm["delta_vs_retained"] = arm["loss"] - anchor_score
    return dict(case=case, seed=r["seed"], start=r["start"]["loss"], arms=arm_results, recovery=recovery,
                delta=da, retained=dict(label=anchor["label"], loss=anchor_score),
                deeper=any(v["delta_vs_retained"] <= -.03 for v in arm_results.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--amended", action="store_true", help="Use the separately registered C8 recovery.")
    amended = parser.parse_args().amended
    jax.config.update("jax_enable_x64", True)
    manifests = ["SHA256SUMS", "RECOVERY-SHA256SUMS"] if amended else ["SHA256SUMS"]
    for name in manifests:
        for line in (HERE / name).read_text().splitlines():
            digest, member = line.split()
            assert digest == sha(HERE / member)
    archive_path = CAMPAIGN_DATA / "an1-20261201/points-r4.jsonl"
    archive = [json.loads(line) for line in archive_path.read_bytes().splitlines()]
    started = time.monotonic()
    outcomes = [check(case, archive, recovery=amended and case == "c8") for case in CASES]
    wins = sum(r["delta"] <= -.03 for r in outcomes)
    summary = dict(outcomes=outcomes, amended=amended, advances=not amended and wins >= 2, threshold_wins=wins,
                   any_deeper_endpoint=any(r["deeper"] for r in outcomes),
                   endpoint_archive_sha256=sha(archive_path), independently_rescored=True,
                   seconds=time.monotonic() - started)
    output = "readout-amended.json" if amended else "readout.json"
    write_json_durable_no_clobber(HERE / output, summary)
    for r in outcomes:
        print(r["case"], {arm: x["loss"] for arm, x in r["arms"].items()},
              "retained", r["retained"]["loss"], "guided delta", r["delta"])
    print("advance", summary["advances"], "deeper", summary["any_deeper_endpoint"])
