"""Reassess the rejected-row opportunity from the exact frozen Ferranti checkpoint."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import jax
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from probe_source import advance

FIELDS = ("logits", "moment", "second_moment", "best", "best_logits")


def comparable(a, b):
    usable_a, usable_b = np.isfinite(a) & (a < 1000), np.isfinite(b) & (b < 1000)
    shared = usable_a & usable_b
    return dict(same_feasibility=bool(np.array_equal(usable_a, usable_b)),
                max_feasible_delta=float(np.max(np.abs(a[shared] - b[shared]), initial=0)))


def main(root):
    import differometor_fast as dff
    import s2ft_base as base
    from skeleton_moves import make_grad_eval

    jax.config.update("jax_enable_x64", True)
    source = (root / "checkpoint.npz").read_bytes()
    cfg = json.loads((root / "input.json").read_text())
    sha = hashlib.sha256(source).hexdigest()
    devices = jax.devices()
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,uuid,driver_version", "--format=csv,noheader"],
                                  text=True).strip()
    if sha != cfg["checkpoint_sha256"] or len(devices) != 1 or devices[0].platform != "gpu" or "A100" not in gpu:
        raise ValueError("input or runtime identity mismatch")
    if os.environ.get("XLA_FLAGS") != "--xla_gpu_deterministic_ops=true":
        raise ValueError("deterministic XLA flag missing")
    rt = dict(job_id=os.environ["SLURM_JOB_ID"], gpu=gpu, jax=jax.__version__,
              jaxlib=jax.lib.__version__, python=sys.version, flags=os.environ["XLA_FLAGS"],
              source_sha=os.environ["ROUTE_SOURCE_SHA"], cluster=os.environ["SLURM_CLUSTER_NAME"],
              environment_sha=hashlib.sha256(subprocess.check_output(
                  [sys.executable, "-m", "pip", "freeze"])).hexdigest(), **cfg)
    write_json_durable_no_clobber(root / "runtime.json", rt)
    with np.load(root / "checkpoint.npz", allow_pickle=False) as receipt:
        state = tuple(receipt[k] for k in FIELDS)
        audition, slope = receipt["audition"], receipt["slope"]
    p = dff.make_fast_objective(cfg["seed"], kind="root", max_time=1e9)._problem
    if p.topology_string != cfg["topology"]:
        raise ValueError("frozen topology mismatch")
    bounds = np.asarray(p.bounds)
    grad = make_grad_eval(p, bounds, 16)

    def replay(indices):
        z, m, v, best, best_z = (x[indices] for x in state)
        _, g = grad(z)
        m, v, update = base.adam_direction(m, v, base.sanitize_grad(g), 51)
        z -= base.audition_lr(51, 300) * update
        return advance((z, m, v, best, best_z), grad, 51, 300, base)

    start = time.monotonic()
    first = replay(audition)
    print("first audition complete", flush=True)
    again = replay(audition)
    print("second audition complete", flush=True)
    full = replay(np.arange(len(state[0])))
    print("full pool complete", flush=True)
    loss = full[3]
    designs = bounds[0] + (bounds[1] - bounds[0]) * base.sigmoid(full[4])
    write_json_durable_no_clobber(root / "result.json", dict(
        rt, status="success", seconds=time.monotonic() - start, audition=audition.tolist(),
        slope=slope.tolist(), repeat=comparable(first[3], again[3]),
        canonical=comparable(first[3], loss[audition]),
        rows=[dict(loss=float(l), design=x.tolist()) if np.isfinite(l) and l < 1000 else None
              for l, x in zip(loss, designs)]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
