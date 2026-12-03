"""Measure c2's selected DX1 template at the cap beside its archived feasible anchor."""

import hashlib
import json
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import CAMPAIGN_DATA
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from response_fit import make_measure


def main():
    from dfbench.problems import UIFOProblem

    jax.config.update("jax_enable_x64", True)
    p = Path(__file__).parent
    template_receipt = json.loads((p / "dx1-response-c2.json").read_text())
    source = Path(template_receipt["source"]).read_bytes()
    assert hashlib.sha256(source).hexdigest() == template_receipt["source_sha256"]
    start = json.loads(source.splitlines()[template_receipt["source_row"]])
    atlas = (CAMPAIGN_DATA / "an1-20261201/points-r4.jsonl").read_bytes()
    eligible = (r for r in map(json.loads, atlas.splitlines())
                if r["topology_seed"] == start["topology_seed"] and r["kind"] == "final")
    anchor = min(eligible, key=lambda row: row["loss"])
    problem = UIFOProblem(size=3, topology_seed=start["topology_seed"])
    measure = make_measure(problem)
    x = np.asarray(start["best_bounded"], dtype=np.float64)
    laser = np.array([len(q) == 2 and isinstance(q[1], str) and q[1] == "power"
                      for q in problem.optimization_pairs])
    assert laser.any()
    thresholds = problem.power_thresholds
    maxima = template_receipt["power_max"]
    power_factor = min(1.0, 0.999 / max(v / thresholds[k] for k, v in maxima.items()))
    reduced = x.copy()
    reduced[laser] *= power_factor
    results = {}
    for name, vec in (("original", x), ("rescaled", reduced), ("retained_final", anchor["x"])):
        signal, objective, feasible = measure(jnp.asarray(vec))
        _, aux = problem.objective_function_aux(jnp.asarray(vec))
        results[name] = dict(signal_norm=float(np.linalg.norm(signal)), feasible=bool(feasible),
                             objective=float(objective), sensitivity=float(aux["sensitivity_loss"]),
                             max_power={k: float(np.max(v)) for k, v in aux["power_values"].items()})
    assert abs(results["retained_final"]["objective"] - anchor["loss"]) < 1e-4
    assert results["rescaled"]["feasible"] and not results["original"]["feasible"]
    row = dict(seed=start["topology_seed"], factor=power_factor, results=results, anchor=anchor["label"],
               atlas_sha256=hashlib.sha256(atlas).hexdigest(), source_sha256=template_receipt["source_sha256"])
    print(json.dumps(row, indent=2), flush=True)
    write_json_durable_no_clobber(p / "c2-cap-diagnostic.json", row)


if __name__ == "__main__":
    main()
