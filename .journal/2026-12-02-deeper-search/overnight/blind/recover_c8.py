"""Run both frozen search arms from C8's measured common feasible start."""

import hashlib
import json
from pathlib import Path
import time

import jax
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from run import Experiment, POLISH_RADII, RADII

HERE = Path(__file__).parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    from dfbench.problems import UIFOProblem

    jax.config.update("jax_enable_x64", True)
    source = HERE / "input-c8.json"
    item = json.loads(source.read_text())
    debug_path = HERE / "c8-cap-debug.json"
    debug = json.loads(debug_path.read_text())
    valid = [row for row in debug["rows"] if row["feasible"] and row["multiplier"] > 0
             and max(v / debug["caps"][k] for k, v in row["power_max"].items()) <= .999]
    measured = max(valid, key=lambda row: row["multiplier"])
    problem = UIFOProblem(size=3, topology_seed=item["row"]["topology_seed"])
    if problem.topology_string != item["topology"]:
        raise ValueError("frozen topology mismatch")
    experiment = Experiment(problem, item["template"], item["row"])
    start_point = experiment.x0.copy()
    start_point[experiment.lasers] *= measured["laser_factor"]
    started = time.monotonic()
    x, start = experiment.evaluate(start_point)
    if not start["feasible"] or start["factor"] != 1. or abs(start["loss"] - measured["loss"]) > 1e-4:
        raise ValueError("calibrated setup did not reproduce the measured start")
    start.update(physics=0., design=x.tolist())
    base_ratio = np.asarray(start["log_ratio"])
    arms = {}
    for treatment, criterion in (("guided", "physics"), ("control", "loss")):
        print("c8 recovery", treatment, "started", flush=True)
        t = time.monotonic()
        search, selected = experiment.round_search((x, start), base_ratio, criterion, RADII, 261203)
        polish, winner = experiment.round_search(selected, base_ratio, "loss", POLISH_RADII, 261204)
        assert len(search) == 64 and len(polish) == 24
        arms[treatment] = dict(search=search, polish=polish, choice=selected[1], best=winner[1],
                               probes=176, seconds=time.monotonic() - t)
        print("c8 recovery", treatment, winner[1]["loss"], flush=True)
    write_json_durable_no_clobber(HERE / "result-c8-recovery.json", dict(
        case="c8", seed=item["row"]["topology_seed"], input_sha256=sha(source),
        source_sha256=sha(HERE / "run.py"), recovery_sha256=sha(Path(__file__)),
        calibration_sha256=sha(debug_path), selected_setup=measured,
        axes=experiment.axes, caps=experiment.caps, start=start, arms=arms, setup_probes=2,
        calibration_probes=2 + len(debug["rows"]), seconds=time.monotonic() - started, jax=jax.__version__))


if __name__ == "__main__":
    main()
