"""Measure the finite and feasible neighborhood around each archived stock reference."""

import hashlib
import json
from pathlib import Path
import time

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import RAW
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from response_fit import make_measure


RADII = (1e-6, 1e-5, 1e-4, .001, .005, .01, .02)


def inspect(case):
    from dfbench.problems import UIFOProblem

    raw = (RAW / "b093-i000-screen-leo" / case / "result.json").read_bytes()
    archived = json.loads(raw)
    problem = UIFOProblem(size=3, topology_seed=archived["topology_seed"])
    axes = [i for i, p in enumerate(problem.optimization_pairs)
            if len(p) == 2 and isinstance(p[1], str) and p[1] == "tuning"][:3]
    assert len(axes) == 3
    laser = np.array([len(p) == 2 and isinstance(p[1], str) and p[1] == "power"
                      for p in problem.optimization_pairs])
    assert laser.any()
    reference = np.asarray(archived["best_bounded"], dtype=np.float64)
    sign = np.where(reference[axes] > 0, -1.0, 1.0)
    directions = np.vstack((np.eye(3), [1., 1.5, 2.]))
    measure = make_measure(problem)
    rows = []
    for factor in (1.0, .99):
        base = reference.copy()
        base[laser] *= factor
        target, initial_loss, initial_feasible = measure(jnp.asarray(base))
        scale = np.linalg.norm(target)
        assert np.isfinite(scale) and scale > 0
        if factor == 1:
            assert bool(initial_feasible) and abs(float(initial_loss) - archived["best"]) < 1e-4
        for direction_index, direction in enumerate(directions):
            for radius in RADII:
                vec = base.copy()
                vec[axes] += direction * sign * radius
                signal, loss, feasible = measure(jnp.asarray(vec))
                error = np.linalg.norm(signal - target) / scale
                assert np.isfinite(error) and np.isfinite(loss)
                rows.append(dict(direction=direction_index, radius=radius, laser_factor=factor,
                                 feasible=bool(feasible), loss=float(loss), zero_loss=float(initial_loss),
                                 zero_feasible=bool(initial_feasible), response_error=float(error)))
    candidates = [r for r in rows if r["direction"] == 3 and r["zero_feasible"] and r["feasible"]
                  and .02 <= r["response_error"] <= .25 and r["loss"] <= r["zero_loss"] + .10]
    return dict(case=case, topology_seed=archived["topology_seed"],
                source_sha256=hashlib.sha256(raw).hexdigest(),
                coordinates=[problem.optimization_pairs[i] for i in axes], rows=rows,
                fit_candidate=min(candidates, key=lambda row: abs(row["response_error"] - .10), default=None))


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    for name in ("r3-c1-s2", "r3-c3-s2"):
        started = time.monotonic()
        result = inspect(name)
        result["seconds"] = time.monotonic() - started
        write_json_durable_no_clobber(Path(__file__).with_name(f"radius-{name}.json"), result)
        print(name, result["fit_candidate"], flush=True)
