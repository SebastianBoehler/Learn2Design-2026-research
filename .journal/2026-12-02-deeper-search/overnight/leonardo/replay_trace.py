"""Measure the first numerical difference along two same-state GPU continuations."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import sys

import jax
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber


def copy(arrays):
    return tuple(array.copy() for array in arrays)


def compare(a, b):
    good_a, good_b = a < 1000, b < 1000
    use = good_a & good_b
    return dict(max_feasible_loss_delta=float(np.max(np.abs(a[use] - b[use]), initial=0)),
                feasible_mismatches=int(np.count_nonzero(good_a != good_b)))


def trace(state, gradient, base):
    current = [copy(state), copy(state)]
    rows = []
    for step in range(50, 83):
        pairs = [gradient(x[0]) for x in current]
        (loss_a, g_a), (loss_b, g_b) = pairs
        finite_a, finite_b = np.isfinite(g_a), np.isfinite(g_b)
        safe_a = np.where(finite_a & finite_b, g_a, 0)
        safe_b = np.where(finite_a & finite_b, g_b, 0)
        denominator = np.maximum(1e-12, np.maximum(np.linalg.norm(safe_a, axis=1), np.linalg.norm(safe_b, axis=1)))
        row = dict(step=step, **compare(loss_a, loss_b),
                   gradient_equal=bool(np.array_equal(g_a, g_b, equal_nan=True)),
                   nonfinite_gradient_counts=[int((~finite_a).sum()), int((~finite_b).sum())],
                   nonfinite_gradient_mismatches=int((finite_a != finite_b).sum()),
                   max_relative_gradient_delta=float(np.max(np.linalg.norm(safe_a - safe_b, axis=1) / denominator)),
                   max_logit_delta=float(np.max(np.abs(current[0][0] - current[1][0]))))
        rows.append(row)
        if step < 82:
            for i, (_, g) in enumerate(pairs):
                z, m, v = current[i]
                m, v, update = base.adam_direction(m, v, base.sanitize_grad(g), step + 1)
                current[i] = (z - base.audition_lr(step + 1, 300) * update, m, v)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("default", "deterministic"))
    parser.add_argument("output", type=Path)
    parser.add_argument("gpu")
    args = parser.parse_args()
    import differometor_fast as dff
    import s2ft_base as base
    from skeleton_moves import make_grad_eval

    jax.config.update("jax_enable_x64", True)
    devices = jax.devices()
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,uuid,driver_version", "--format=csv,noheader"],
                                  text=True).strip()
    if len(devices) != 1 or devices[0].platform != "gpu" or args.gpu not in gpu:
        raise ValueError(f"GPU identity mismatch: {devices}, {gpu}")
    root = args.output
    config = json.loads((root / "input.json").read_text())
    path = root / "checkpoint.npz"
    checked_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    if checked_hash != config["checkpoint_sha256"]:
        raise ValueError("checkpoint hash mismatch")
    with np.load(path, allow_pickle=False) as receipt:
        ids = receipt["audition"]
        state = tuple(receipt[k][ids] for k in ("logits", "moment", "second_moment"))
    expected_flag = "--xla_gpu_deterministic_ops=true" if args.mode == "deterministic" else ""
    if os.environ.get("XLA_FLAGS", "") != expected_flag:
        raise ValueError("unexpected XLA flags")
    runtime = dict(job_id=os.environ["SLURM_JOB_ID"], cluster=os.environ["SLURM_CLUSTER_NAME"],
                   source_sha=os.environ["REPLAY_SOURCE_SHA"],
                   cluster_class=args.gpu, gpu=gpu, jax=jax.__version__, jaxlib=jax.lib.__version__,
                   python=sys.version, mode=args.mode, flags=expected_flag, input_sha=checked_hash,
                   topology_seed=config["seed"], optimizer_seed=config["optimizer_seed"], candidate_ids=ids.tolist(),
                   dependency_environment_sha=hashlib.sha256(subprocess.check_output(
                       [sys.executable, "-m", "pip", "freeze"])).hexdigest())
    write_json_durable_no_clobber(root / f"runtime-{args.mode}.json", runtime)
    started = time.monotonic()
    problem = dff.make_fast_objective(config["seed"], kind="root", max_time=1e9)._problem
    if problem.topology_string != config["topology"]:
        raise ValueError("retained topology mismatch")
    result = trace(state, make_grad_eval(problem, np.asarray(problem.bounds), 16), base)
    write_json_durable_no_clobber(root / f"{args.mode}.json", dict(
        runtime, status="success", seconds=time.monotonic() - started, rows=result))


if __name__ == "__main__":
    main()
