"""Measure fixed-power cap margins and common/differential tuning conditioning."""

from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).resolve().parent
BLIND = HERE.parent / "blind"
sys.path.insert(0, str(BLIND))
from run import Experiment

STEP = 1e-4
DIRECTIONS = ("common", "differential")
PROBES = (("center", None, 0), *((f"{mode}{sign:+}", axis, sign)
           for axis, mode in enumerate(DIRECTIONS) for sign in (-1, 1)))


def read(path):
    raw = path.read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def measure(experiment, x):
    if np.any(x < experiment.bounds[0]) or np.any(x > experiment.bounds[1]):
        raise ValueError("fixed-power perturbation exceeds native bounds")
    loss, feasible, powers, transfer, ratio = experiment.probe(jnp.asarray(x))
    transfer = np.asarray(transfer).ravel()
    ratio = np.asarray(ratio).ravel()
    if not np.isfinite(loss) or not np.isfinite(transfer).all() or not np.isfinite(ratio).all():
        raise ValueError("nonfinite stock or response measurement")
    utilization = {k: float(np.max(powers[k])) / cap for k, cap in experiment.caps.items()}
    if not all(np.isfinite(v) for v in utilization.values()) or bool(feasible) != (max(utilization.values()) <= 1):
        raise ValueError("stock feasibility disagrees with power margins")
    return dict(loss=float(loss), feasible=bool(feasible), utilization=utilization,
                design=x.tolist(), transfer_real=transfer.real.tolist(),
                transfer_imag=transfer.imag.tolist(), log_ratio=ratio.tolist()), transfer


def power_block(experiment, start, factor):
    x = start.copy()
    x[experiment.lasers] *= factor
    rows, responses = {}, {}
    for key, axis, sign in PROBES:
        y = x.copy()
        if axis is not None:
            indices = [item[2] for item in experiment.axes[:2]]
            y[indices] += sign * STEP * experiment.basis[:2, axis]
        rows[key], responses[key] = measure(experiment, y)
    norm = np.linalg.norm(responses["center"])
    if norm <= 0 or not np.isfinite(norm):
        raise ValueError("relative response undefined")
    slopes = np.stack([(responses[f"{mode}+1"] - responses[f"{mode}-1"]) / (2 * STEP * norm)
                       for mode in DIRECTIONS], axis=1)
    singular = np.linalg.svd(np.vstack([slopes.real, slopes.imag]), compute_uv=False)
    return dict(rows=rows, response_singular_values_per_degree=singular.tolist(),
                response_column_norms_per_degree=dict(zip(DIRECTIONS, np.linalg.norm(slopes, axis=0).tolist())))


def run(case):
    from dfbench.problems import UIFOProblem

    started = time.monotonic()
    item, input_hash = read(BLIND / f"input-{case}.json")
    suffix = "-recovery" if case == "c8" else ""
    prior, result_hash = read(BLIND / f"result-{case}{suffix}.json")
    if prior["input_sha256"] != input_hash:
        raise ValueError("blind start does not match frozen input")
    problem = UIFOProblem(size=3, topology_seed=item["row"]["topology_seed"])
    if problem.topology_string != item["topology"]:
        raise ValueError("frozen topology mismatch")
    experiment = Experiment(problem, item["template"], item["row"])
    start = np.asarray(prior["start"]["design"], dtype=np.float64)
    nominal = power_block(experiment, start, 1.)
    center = nominal["rows"]["center"]
    if not center["feasible"] or abs(center["loss"] - prior["start"]["loss"]) > 1e-4:
        raise ValueError("stock center does not match frozen start")
    reduced = power_block(experiment, start, .99)
    return dict(case=case, seed=item["row"]["topology_seed"], input_sha256=input_hash,
                blind_result_sha256=result_hash, axes=experiment.axes[:2], lasers=experiment.lasers,
                caps=experiment.caps, step_degrees=STEP, blocks={"1.00": nominal, "0.99": reduced},
                stock_calls=10, auxiliary_simulations=10, seconds=time.monotonic() - started)


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    source = {path.name: sha256(path.read_bytes()).hexdigest()
              for path in (Path(__file__), BLIND / "run.py",
                           BLIND.parents[3] / "lab/dx1/template.py", HERE / "optical-protocol.md")}
    runtime = dict(jax=jax.__version__, jaxlib=jax.lib.__version__, dfbench=version("dfbench"),
                   differometor=version("differometor"), python=platform.python_version(),
                   device=str(jax.devices()[0]), x64=jax.config.jax_enable_x64)
    assert jax.devices()[0].platform == "cpu"
    for case in ("c2", "c8", "c9"):
        result = run(case)
        write_json_durable_no_clobber(HERE / f"optical-{case}.json", dict(result, source=source, runtime=runtime))
        print(case, result["seconds"], flush=True)
