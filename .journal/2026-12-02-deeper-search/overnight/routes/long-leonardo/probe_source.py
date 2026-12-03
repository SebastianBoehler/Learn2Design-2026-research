"""Paired pilot of protected exploration slots after a shared full-grid probe."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time

import jax
import numpy as np


def features(a, b):
    a, b = [np.where(np.isfinite(v) & (v < 1000), np.clip(v, -2, 8), 8) for v in (a, b)]
    return np.column_stack((a, b, a - b))


def predict(x, model):
    return np.column_stack((x, np.tanh(x @ model["hidden"] + model["offset"]), np.ones(len(x)))) @ model["coef"]


def select(best, z, scores):
    order = np.argsort(best, kind="stable")
    keep = order[:12].tolist()
    unit = 1 / (1 + np.exp(-np.clip(z, -40, 40)))
    for i in np.argsort(scores, kind="stable"):
        if i not in keep and np.isfinite(best[i]) and best[i] < 1000 and np.min(
            np.sqrt(np.mean((unit[keep] - unit[i]) ** 2, axis=1))
        ) >= 0.1:
            keep.append(int(i))
            if len(keep) == 16:
                break
    keep.extend(i for i in order if i not in keep)
    return np.array(keep[:16])


def advance(state, grad, begin, end, base):
    z, m, v, best, best_z = (x.copy() for x in state)
    for step in range(begin, end + 1):
        loss, g = grad(z)
        better = loss < best
        best[better], best_z[better] = loss[better], z[better]
        if step < end:
            m, v, delta = base.adam_direction(m, v, base.sanitize_grad(g), step + 1)
            z -= base.audition_lr(step + 1, 300) * delta
    return z, m, v, best, best_z


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("campaign", type=Path)
    args = parser.parse_args()
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
    import differometor_fast as dff
    import s2ft_base as base
    from skeleton_moves import make_grad_eval, kind
    jax.config.update("jax_enable_x64", True)
    devices = jax.devices()
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,uuid,driver_version", "--format=csv,noheader"],
                                  text=True).strip()
    if len(devices) != 1 or devices[0].platform != "gpu" or "H100" not in gpu:
        raise RuntimeError(f"Expected exactly one Ferranti H100, saw {devices}, {gpu}")
    config = json.loads((args.campaign.parent / "payload/cases.json").read_text())
    case = config[args.case]
    model = np.load(args.campaign.parent / "payload/model.npz", allow_pickle=False)
    initial = time.monotonic()
    job = os.environ["SLURM_JOB_ID"]
    runtime = dict(case=case, devices=[str(d) for d in devices], gpu=gpu, jax=jax.__version__,
                   job_id=job, env_sha=os.environ["DIFO_ENV_SHA"], source_sha=os.environ["DIFO_SOURCE_SHA"])
    write_json_durable_no_clobber(args.campaign / "runtime.json", runtime)
    obj = dff.make_fast_objective(case["topology_seed"], kind="root", max_time=1e9)
    problem = obj._problem
    assert problem.topology_string == case["topology"]
    keys = [base.pair_key(pair) for pair in problem.optimization_pairs]
    lb, ub = np.asarray(problem.bounds)
    rng = np.random.default_rng(case["optimizer_seed"])
    library = json.loads(Path("assets/lib-v5.json").read_text())["entries"]
    excluded = set(case["excluded_orbits"]) | base.own_orbit(case["topology"])
    lib = [e for e in library if e["topology"] not in excluded]
    donors = rng.choice(len(lib), 96, replace=False)
    x = np.empty((128, len(keys)))
    x[:96] = np.stack([base.transplant(lib[i]["kv"], keys, lb, ub) for i in donors])
    x[96:] = lb + (ub - lb) * rng.random(x[96:].shape)
    tunes = np.asarray([kind(k) == "tuning" for k in keys])
    x[96:, tunes] = rng.choice((-359.99856, 359.99856), (32, int(tunes.sum())))
    z = base.bounded_to_z(x, lb, ub)
    grad = make_grad_eval(problem, np.asarray(problem.bounds), 16)
    state = advance((z, np.zeros_like(z), np.zeros_like(z), np.full(len(z), np.inf), z), grad, 0, 20, base)
    z, m, v, best, best_z = state
    step20 = best.copy()
    # Advance once from the already evaluated step 20 and keep optimizer moments.
    _, g = grad(z)
    m, v, delta = base.adam_direction(m, v, base.sanitize_grad(g), 21)
    z -= base.audition_lr(21, 300) * delta
    state = advance((z, m, v, best, best_z), grad, 21, 50, base)
    z, m, v, best, best_z = state
    policies = {
        "audition": np.argsort(best, kind="stable")[:16],
        "diverse": select(best, best_z, best),
        "learned": select(best, best_z, predict(features(step20, best), model)),
    }
    _, g = grad(z)
    m, v, delta = base.adam_direction(m, v, base.sanitize_grad(g), 51)
    z -= base.audition_lr(51, 300) * delta
    state = z, m, v, best, best_z
    results = {}
    for name, ids in policies.items():
        started = time.monotonic()
        _, _, _, merits, points = advance(tuple(a[ids] for a in state), grad, 51, 300, base)
        valid = np.isfinite(merits) & (merits < 1000)
        clean = [float(a) if v else None for a, v in zip(merits, valid, strict=True)]
        results[name] = dict(rows=ids.tolist(), loss=clean, feasible=int(valid.sum()),
                             best=min((v for v in clean if v is not None), default=None),
                             seconds=time.monotonic() - started,
                             best_bounded=None if not valid.any() else
                             (lb + (ub - lb) * base.sigmoid(points[int(np.argmin(merits))])).tolist())
        print(name, results[name]["best"], flush=True)
    write_json_durable_no_clobber(args.campaign / "result.json",
      dict(runtime, status="success", results=results, starts=len(z), seconds=time.monotonic() - initial))


if __name__ == "__main__":
    main()
