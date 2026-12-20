"""Rescore one saved design on unmodified dfbench, independently of DIFO."""

import json
from pathlib import Path
import sys

import jax
import numpy as np
from dfbench.problems import UIFOProblem


def verify(result):
    if not (
        result["metal_dispatches"] > 0 and result["queries"] > 0 and 0 < result["last_admitted"] <= result["budget"]
    ):
        raise ValueError("Invalid Metal clock or query count")
    jax.config.update("jax_enable_x64", True)
    p = UIFOProblem(size=3, topology_seed=result["topology_seed"], n_frequencies=50)
    keys = ["|".join(map(repr, pair)) for pair in p.optimization_pairs]
    if p.topology_string != result["topology"] or keys != result["keys"]:
        raise ValueError("Layout or parameter order mismatch")
    x = np.asarray(result["x"], dtype=float)
    lo, hi = p.bounds
    if x.shape != lo.shape or not ((x >= lo) & (x <= hi)).all():
        raise ValueError("Design outside the original parameter box")
    _, aux = jax.device_get(p.objective_function_aux(x))
    powers = {name: float(np.max(values)) for name, values in aux["power_values"].items()}
    if not bool(aux["is_feasible"]) or float(aux["penalty"]) != 0:
        raise ValueError(f"Failed stock power checks: {powers}")
    score = float(aux["sensitivity_loss"])
    if not np.isfinite(score):
        raise ValueError("Nonfinite reference score")
    return dict(reference=score, delta=score - result["best"], powers=powers, longest_m=float(x[hi == 4000].max()))


if __name__ == "__main__":
    print(json.dumps(verify(json.loads(Path(sys.argv[1]).read_bytes())), allow_nan=False))
