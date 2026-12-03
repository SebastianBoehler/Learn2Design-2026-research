"""Measure the geometrically routed squeezer on the already cap-calibrated c2/c9 starts."""
from contextlib import redirect_stdout
import hashlib
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from differometor.components import signal_detector
from differometor.simulate import simulate

jax.config.update("jax_enable_x64", True)

DATA = Path(".journal/2026-12-02-deeper-search/overnight/blind")
CASES = {"c2": "41", "c9": "01"}
ANGLES = (0., 45., 90., 135.)


def measure(case, chosen_port):
    before = time.monotonic()
    raw = (DATA / f"result-{case}.json").read_bytes()
    receipt = json.loads(raw)
    with redirect_stdout(sys.stderr):
        problem = UIFOProblem(size=3, topology_seed=receipt["seed"])
    selected = receipt["start"]
    base = np.asarray(selected["design"])
    idx = {tuple(p): j for j, p in enumerate(problem.optimization_pairs)
           if not isinstance(p[0], (list, tuple))}
    db, angle = idx[f"boundary{chosen_port}", "db"], idx[f"boundary{chosen_port}", "angle"]
    pair = problem._q_metadata[0]

    @jax.jit
    def eval_all(x):
        val, aux = problem.objective_function_aux(x)
        carrier, sideband, qn = simulate(**{**problem._q_arrays, "optimized_parameters": x})
        response = signal_detector(carrier, sideband)[pair]
        h = response[0] - response[1] if problem._homodyne else response[0]
        return val, aux, h, qn

    rows = []
    for db_val, phase in ((0., 0.), *((10., deg) for deg in ANGLES)):
        v = base.copy()
        v[db], v[angle] = db_val, phase
        val, aux, h, q = eval_all(jnp.asarray(v))
        q, h = np.asarray(q), np.asarray(h)
        if not rows:
            h0, q0 = h, q
        ratio = q / q0
        rows.append(dict(db=db_val, angle=phase, value=float(val),
                         loss=float(aux["sensitivity_loss"]), feasible=bool(aux["is_feasible"]),
                         signal_relative_norm=float(np.linalg.norm(h-h0)/np.linalg.norm(h0)),
                         q_asd_ratio_min=float(ratio.min()), q_asd_ratio_max=float(ratio.max()),
                         q_asd_log10_ratio_mean=float(np.log10(ratio).mean()),
                         caps={k: float(v.max()) for k, v in aux["power_values"].items()}))
    return dict(case=case, topology=problem.topology_string, readout="H" if problem._homodyne else "D",
                squeezer=chosen_port, template_start_sha256=hashlib.sha256(raw).hexdigest(),
                selected_db=float(base[db]), selected_angle=float(base[angle]),
                boundary_mirror_r=float(base[idx[f"m{chosen_port}", "reflectivity"]]),
                rows=rows, seconds=time.monotonic()-before)


if __name__ == "__main__":
    for case, port in CASES.items():
        print(json.dumps(measure(case, port)), flush=True)
