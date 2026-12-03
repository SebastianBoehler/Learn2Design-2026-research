"""Repeat the nominal-power response block at half the measured radius."""

import json
from pathlib import Path
import time

import jax
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
import optical_probe as probe


HERE = Path(__file__).resolve().parent


def run(case):
    from dfbench.problems import UIFOProblem

    started = time.monotonic()
    prior, prior_hash = probe.read(HERE / f"optical-{case}.json")
    item, input_hash = probe.read(probe.BLIND / f"input-{case}.json")
    assert prior["input_sha256"] == input_hash
    problem = UIFOProblem(size=3, topology_seed=prior["seed"])
    assert problem.topology_string == item["topology"]
    experiment = probe.Experiment(problem, item["template"], item["row"])
    before = prior["blocks"]["1.00"]
    assert prior["step_degrees"] == 2 * probe.STEP
    after = probe.power_block(experiment, np.asarray(before["rows"]["center"]["design"]), 1.0)
    assert before["rows"]["center"] == after["rows"]["center"]
    # Retain exact magnitudes so rounding in the readout cannot change the call.
    large, small = (np.asarray(block["response_singular_values_per_degree"])
                    for block in (before, after))
    large_cond, small_cond = large[0] / large[1], small[0] / small[1]
    result = dict(case=case, step_degrees=probe.STEP, prior_sha256=prior_hash,
                  input_sha256=input_hash, block=after, condition_full=float(large_cond),
                  condition_half=float(small_cond), persistent_above_20=bool(min(large_cond, small_cond) > 20),
                  stock_calls=5, auxiliary_simulations=5, seconds=time.monotonic() - started)
    result["source_sha256"] = probe.sha256(Path(__file__).read_bytes()).hexdigest()
    result["protocol_sha256"] = probe.sha256((HERE / "optical-half-step.md").read_bytes()).hexdigest()
    return result


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    assert jax.devices()[0].platform == "cpu"
    probe.STEP *= .5
    for case in ("c2", "c8", "c9"):
        result = run(case)
        write_json_durable_no_clobber(HERE / f"half-{case}.json", result)
        print(json.dumps({key: value for key, value in result.items() if key != "block"}), flush=True)
