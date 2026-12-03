"""Small CPU-only perturbations with fixed carrier/geometry and a routed DC control."""
import json
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from differometor.simulate import run_build_step, simulate
from differometor.components import signal_detector

from lab.finesse_check.simple_setups import mich

jax.config.update("jax_enable_x64", True)
DATA = Path(".journal/day-review-20261011/fused2/data/lab/raw/b093-i000-screen-leo")
SETTINGS = [(0.0, 0.0), (10.0, 0.0), (10.0, 45.0), (10.0, 90.0), (10.0, 135.0)]


def assess_uifo(case):
    archive = json.loads((DATA / case / "result.json").read_text())
    problem = UIFOProblem(size=3, topology_seed=archive["topology_seed"])
    db = [i for i, pair in enumerate(problem.optimization_pairs) if pair[1] == "db"]
    angle = [i for i, pair in enumerate(problem.optimization_pairs) if pair[1] == "angle"]
    quantum = jax.jit(lambda x: simulate(**{**problem._q_arrays, "optimized_parameters": x}))
    bounds = np.asarray(problem.bounds)
    rng = np.random.default_rng(20261203)
    starts = {
        "retained": np.asarray(archive["best_bounded"]),
        "random_1": rng.uniform(bounds[0], bounds[1]),
        "random_2": rng.uniform(bounds[0], bounds[1]),
    }
    out = {}
    for name, start in starts.items():
        rows = []
        for gain, phase in SETTINGS:
            x = start.copy()
            x[db], x[angle] = gain, phase
            x = jnp.asarray(x)
            val, aux = problem.objective_function_aux(x)
            _, _, q = quantum(x)
            q = np.asarray(q)
            if not rows:
                baseline = q
            rows.append(
                dict(db=gain, angle_deg=phase, objective=float(val),
                     loss=float(aux["sensitivity_loss"]), feasible=bool(aux["is_feasible"]),
                     q_asd_max_rel=float(np.max(np.abs(q / baseline - 1))),
                     power_max={k: float(v.max()) for k, v in aux["power_values"].items()})
            )
        out[name] = rows
    return dict(seed=problem.topology_seed, topology=problem.topology_string,
                homodyne=bool(problem._homodyne), squeeze_parameters=len(db),
                archived_best=archive["best"], cases=out)


def assess_control():
    setup = mich("space_modulation")
    freqs = jnp.logspace(jnp.log10(20), jnp.log10(5000), 50)
    arrays, detectors, *_ = run_build_step(
        setup, [("f", "frequency")], freqs, [("sq", "db"), ("sq", "angle")]
    )
    evaluate = jax.jit(lambda x: simulate(**{**arrays, "optimized_parameters": x}))
    rows = []
    for gain, phase in SETTINGS:
        c, s, q = evaluate(jnp.asarray([gain, phase]))
        signal = np.abs(np.asarray(signal_detector(c, s)[detectors]))
        q = np.asarray(q)
        if not rows:
            baseline, signal_baseline = q, signal
        rows.append(dict(db=gain, angle_deg=phase,
                         q_asd_ratio_min=float(np.min(q / baseline)),
                         q_asd_ratio_max=float(np.max(q / baseline)),
                         q_log10_mean_ratio=float(np.mean(np.log10(q / baseline))),
                         signal_rel_max=float(np.max(np.abs(signal / signal_baseline - 1)))))
    return rows


if __name__ == "__main__":
    print(json.dumps({"routed_dc_control": assess_control(),
                      "uifo": {case: assess_uifo(case) for case in ("r3-c1-s2", "r3-c3-s2")}},
                     indent=2))
