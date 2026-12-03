"""Matched fixed-work continuations from two distinct archived optical routes."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np

from charts import Chart, prop_of
from opt import build_step

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

STEPS, BLOCK, CUTOFF = 2500, 25, 32 * 60


def calibrated_start(problem, inputs, lasers):
    def power_ratios(aux):
        return np.maximum.reduce([
            np.max(np.asarray(aux["power_values"][k]).reshape(len(inputs), -1), axis=1) / cap
            for k, cap in problem.power_thresholds.items()
        ])
    measure = jax.jit(jax.vmap(problem.objective_function_aux))
    _, aux = measure(jnp.asarray(inputs))
    nominal = np.minimum(1., .999 / np.maximum(power_ratios(aux), np.finfo(float).tiny))
    if not np.isfinite(nominal).all():
        raise ValueError("invalid nominal cap scaling")
    selected = np.zeros(len(inputs), dtype=bool)
    start = inputs.copy()
    rows = []
    for scale in (1., .5, .25, .125, .0625):
        points = inputs.copy()
        points[:, lasers] *= (scale * nominal)[:, None]
        _, aux = measure(jnp.asarray(points))
        feasible = np.asarray(aux["is_feasible"], bool)
        new = feasible & ~selected
        start[new] = points[new]
        selected |= feasible
        ratio = power_ratios(aux)
        if not np.isfinite(ratio).all():
            raise ValueError("invalid calibrated cap ratios")
        rows.append(dict(scale=scale, feasible=feasible.tolist(), max_power_ratio=ratio.tolist()))
    start[~selected] = points[~selected]
    return start, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_path", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("gpu")
    args = parser.parse_args()
    import differometor_fast as dff

    jax.config.update("jax_enable_x64", True)
    devices = jax.devices()
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,uuid,driver_version", "--format=csv,noheader"],
                                  text=True).strip()
    if len(devices) != 1 or devices[0].platform != "gpu" or args.gpu not in gpu:
        raise ValueError(f"GPU identity mismatch: {devices}, {gpu}")
    source = args.case_path.read_bytes()
    case = json.loads(source)
    runtime = dict(case=case["case"], seed=case["topology_seed"], gpu=gpu, jax=jax.__version__,
                   jaxlib=jax.lib.__version__, python=sys.version, job_id=os.environ["SLURM_JOB_ID"],
                   cluster=os.environ["SLURM_CLUSTER_NAME"], flags=os.environ["XLA_FLAGS"],
                   source_sha=os.environ["ROUTE_SOURCE_SHA"], inputs_sha=hashlib.sha256(source).hexdigest(),
                   environment_sha=hashlib.sha256(subprocess.check_output(
                       [sys.executable, "-m", "pip", "freeze"])).hexdigest())
    write_json_durable_no_clobber(args.out / "runtime.json", runtime)
    began = time.monotonic()
    p = dff.make_fast_problem(case["topology_seed"])
    if p.topology_string != case["topology"]:
        raise ValueError("frozen topology mismatch")
    pairs, (lb, ub) = p.optimization_pairs, np.asarray(p.bounds)
    chart = Chart("lbox", pairs, lb, ub)
    lasers = [i for i, pair in enumerate(pairs) if prop_of(pair) == "power"]
    labels = ("original", "alternate")
    inputs = np.array([r["vector"] for arm in labels for r in case["arms"][arm]["rows"]])
    if inputs.shape != (12, len(lb)) or not lasers or np.any(inputs < lb) or np.any(inputs > ub):
        raise ValueError("invalid matched input vectors")
    initial, setup = calibrated_start(p, inputs, lasers)
    y = chart.from_x(initial)
    n = len(y)
    z = np.zeros_like(y)
    state = (y, z, z.copy(), np.zeros(n), np.full(n, .015), np.full(n, np.inf), y.copy())
    runner = build_step(p.objective_function_aux, chart, lasers, "proj")
    curve = []
    for step in range(0, STEPS, BLOCK):
        if time.monotonic() - began >= CUTOFF:
            break
        age = step / STEPS
        state = (*state[:4], np.full(n, .015 * (.0005 / .015)**age), *state[5:])
        advanced, _, ok = runner(tuple(jnp.asarray(x) for x in state), np.zeros(BLOCK))
        state = tuple(np.asarray(x) for x in advanced)
        curve.append(dict(steps=step + BLOCK, feasible_loss=[
            float(v) if np.isfinite(v) else None for v in state[5]], finite_update=ok.tolist(),
            elapsed=time.monotonic() - began))
        if (step + BLOCK) % 250 == 0:
            print(step + BLOCK, curve[-1]["feasible_loss"], flush=True)
    if not curve:
        raise ValueError("resource cutoff before the first block")
    designs = [chart.to_x(y).tolist() if np.isfinite(v) else None for y, v in zip(state[6], state[5])]
    write_json_durable_no_clobber(args.out / "result.json", dict(
        runtime, status="success", arms=labels, setup=setup, curve=curve, designs=designs,
        elapsed=time.monotonic() - began, steps=curve[-1]["steps"]))


if __name__ == "__main__":
    main()
