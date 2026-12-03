"""Use the measured local radius to make the earlier matched fit scale-aware."""

import hashlib
import json
from pathlib import Path
import time

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import RAW
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from response_fit import Trial, joint, make_measure, sequential


HERE = Path(__file__).parent


def fit(case):
    from dfbench.problems import UIFOProblem

    scan_raw = (HERE / f"radius-{case}.json").read_bytes()
    scan = json.loads(scan_raw)
    candidate = scan["fit_candidate"]
    provenance = dict(case=case, scan_sha256=hashlib.sha256(scan_raw).hexdigest())
    if not candidate:
        return dict(provenance, state="no eligible perturbation")
    raw = (RAW / "b093-i000-screen-leo" / case / "result.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != scan["source_sha256"]:
        raise ValueError("archive source does not match radius audit")
    reference = json.loads(raw)
    problem = UIFOProblem(size=3, topology_seed=reference["topology_seed"])
    x = np.asarray(reference["best_bounded"], dtype=np.float64)
    indices = np.array([i for i, p in enumerate(problem.optimization_pairs)
                        if len(p) == 2 and isinstance(p[1], str) and p[1] == "tuning"][:3])
    lasers = np.array([len(p) == 2 and isinstance(p[1], str) and p[1] == "power"
                       for p in problem.optimization_pairs])
    x[lasers] *= candidate["laser_factor"]
    measure = make_measure(problem)
    target, loss, feasible = measure(jnp.asarray(x))
    if not bool(feasible) or abs(float(loss) - candidate["zero_loss"]) > 1e-6:
        raise ValueError("radius-audit reference mismatch")
    perturbed = x.copy()
    directions = np.where(x[indices] > 0, -1.0, 1.0) * np.array([1., 1.5, 2.])
    radius = candidate["radius"]
    perturbed[indices] += radius * directions
    scale = radius / .02
    bounds = np.clip((np.asarray(problem.bounds)[:, indices] - perturbed[indices]) / scale, -.08, .08)

    def evaluate(normalized):
        actual = perturbed.copy()
        actual[indices] += scale * np.asarray(normalized)
        return measure(jnp.asarray(actual))

    arms = {}
    for solver in (sequential, joint):
        trial = Trial(evaluate, np.zeros(3), np.arange(3), target)
        started = time.monotonic()
        solver(trial, np.zeros(3), bounds)
        if len(trial.rows) != 64:
            raise ValueError("unequal probe counts")
        initial = trial.rows[0]
        if abs(candidate["response_error"] - initial["residual"]) > 1e-6 or not initial["feasible"]:
            raise ValueError("starting probe did not reproduce the selected audit point")
        accepted = [r for r in trial.rows if r["feasible"] and r["residual"] <= 0.1 * initial["residual"]
                    and r["loss"] <= float(loss) + .01]
        arms[solver.__name__] = dict(rows=trial.rows, passed=bool(accepted), seconds=time.monotonic() - started)
    return dict(provenance, state="completed", reference_loss=float(loss), degree_scale=scale,
                start_tunings=perturbed[indices].tolist(), candidate=candidate, arms=arms)


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    for name in ("r3-c1-s2", "r3-c3-s2"):
        result = fit(name)
        write_json_durable_no_clobber(HERE / f"adaptive-fit-{name}.json", result)
        print(name, result["state"], {k: v["passed"] for k, v in result.get("arms", {}).items()}, flush=True)
