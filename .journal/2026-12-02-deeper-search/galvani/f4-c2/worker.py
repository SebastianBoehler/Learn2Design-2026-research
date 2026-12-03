"""Full-pool development assay with a fixed saved continuation and repeated protected slate."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

import jax
import numpy as np

from probe_source import advance


FIELDS = ("logits", "moment", "second_moment", "best", "best_logits")


def slate(step20, step50):
    order = np.argsort(step50, kind="stable")
    keep = order[:12].tolist()
    valid = np.isfinite(step20) & np.isfinite(step50) & (step20 < 1000) & (step50 < 1000)
    slope = np.full(len(step50), np.inf)
    slope[valid] = step50[valid] - step20[valid]
    keep += [int(i) for i in np.argsort(slope, kind="stable") if valid[i] and i not in keep][:4]
    keep.extend(int(i) for i in order if i not in keep)
    return order[:16], np.asarray(keep[:16])


def pool(problem, case, base, kind):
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
    return base.bounded_to_z(x, lb, ub), [lib[i]["topology"] for i in donors] + [None] * 32


def update(state, grad, step, base):
    z, m, v, best, best_z = state
    _, g = grad(z)
    m, v, delta = base.adam_direction(m, v, base.sanitize_grad(g), step)
    return z - base.audition_lr(step, 300) * delta, m, v, best, best_z


def save_state(path, state, **extras):
    with path.open("xb") as f:
        np.savez_compressed(f, **dict(zip(FIELDS, state, strict=True)), **extras)
        f.flush()
        os.fsync(f.fileno())
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(values):
    return [float(v) if np.isfinite(v) and v < 1000 else None for v in values]


def compare(a, b):
    a, b = np.asarray(a), np.asarray(b)
    af = np.isfinite(a) & (a < 1000)
    bf = np.isfinite(b) & (b < 1000)
    valid = af & bf
    return dict(feasibility_equal=bool(np.array_equal(af, bf)),
                max_feasible_difference=float(np.max(np.abs(a[valid] - b[valid]), initial=0)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("output", type=Path)
    parser.add_argument("gpu")
    args = parser.parse_args()
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
    import differometor_fast as dff
    import s2ft_base as base
    from skeleton_moves import make_grad_eval, kind

    jax.config.update("jax_enable_x64", True)
    devices = jax.devices()
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,uuid,driver_version,memory.total",
                                   "--format=csv,noheader"], text=True).strip()
    if len(devices) != 1 or devices[0].platform != "gpu" or args.gpu not in gpu:
        raise RuntimeError(f"Expected one {args.gpu}, saw {devices}, {gpu}")
    case = json.loads(Path(__file__).with_name("cases.json").read_text())[args.case]
    out = args.output
    runtime = dict(case=case, devices=[str(d) for d in devices], gpu=gpu, jax=jax.__version__,
                   jaxlib=jax.lib.__version__, python=sys.version, host=platform.node(), os=platform.platform(),
                   job_id=os.environ["SLURM_JOB_ID"], cluster=os.environ["SLURM_CLUSTER_NAME"],
                   cpus=os.environ.get("SLURM_CPUS_PER_TASK"), node_list=os.environ.get("SLURM_JOB_NODELIST"),
                   account=os.environ.get("SLURM_JOB_ACCOUNT"), partition=os.environ.get("SLURM_JOB_PARTITION"),
                   environment_sha=os.environ["DEEPER_ENV_SHA"], source_sha=os.environ["DEEPER_SOURCE_SHA"],
                   fingerprint=hashlib.sha256(subprocess.check_output([sys.executable, "-m", "pip", "freeze"])).hexdigest())
    write_json_durable_no_clobber(out / "runtime.json", runtime)
    initial = time.monotonic()
    problem = dff.make_fast_objective(case["topology_seed"], kind="root", max_time=1e9)._problem
    if problem.topology_string != case["topology"]:
        raise ValueError("fixed topology identity mismatch")
    z, donors = pool(problem, case, base, kind)
    grad = make_grad_eval(problem, np.asarray(problem.bounds), 16)
    state = advance((z, np.zeros_like(z), np.zeros_like(z), np.full(len(z), np.inf), z), grad, 0, 20, base)
    step20 = state[3].copy()
    state = advance(update(state, grad, 21, base), grad, 21, 50, base)
    step50 = state[3].copy()
    audition, slope = slate(step20, step50)
    checkpoint = save_state(out / "checkpoint.npz", state, step20=step20, audition=audition, slope=slope)
    with np.load(out / "checkpoint.npz", allow_pickle=False) as receipt:
        restored = tuple(receipt[k] for k in FIELDS)
    if not all(np.array_equal(a, b) for a, b in zip(restored, state, strict=True)):
        raise ValueError("checkpoint failed exact round trip")

    def replay(ids):
        selected = tuple(a[ids] for a in restored)
        merit, gradient = grad(selected[0])
        outcome = advance(update(selected, grad, 51, base), grad, 51, 300, base)
        return merit, gradient, outcome[3]

    m1, g1, r1 = replay(audition)
    m2, g2, r2 = replay(audition)
    m3, g3, r3 = (a[::-1] for a in replay(audition[::-1]))
    mid = advance(update(state, grad, 51, base), grad, 51, 150, base)
    end = advance(update(mid, grad, 151, base), grad, 151, 300, base)
    endpoint = save_state(out / "endpoint.npz", end, step150=mid[3], bounds=np.asarray(problem.bounds))
    repeated = {"same_order": (m2, g2, r2), "reverse_order": (m3, g3, r3)}
    parity = {k: dict(first=compare(m1, m), end=compare(r1, r),
                     gradient_equal=bool(np.array_equal(g1, g, equal_nan=True)))
              for k, (m, g, r) in repeated.items()}
    parity["canonical"] = {"end": compare(r1, end[3][audition])}
    write_json_durable_no_clobber(out / "result.json", dict(
        runtime, status="success", seconds=time.monotonic() - initial, donors=donors,
        audition=audition.tolist(), slope=slope.tolist(), parity=parity,
        checkpoint_sha256=checkpoint, endpoint_sha256=endpoint,
        best50=clean(step50), best150=clean(mid[3]), best300=clean(end[3])))


if __name__ == "__main__":
    main()
