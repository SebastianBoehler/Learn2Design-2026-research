"""Run four matched deterministic continuations and preserve partial receipts."""

import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import jax
import numpy as np

from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber

FIELDS = ("logits", "moment", "second_moment", "best", "best_logits")
CUTOFF = 3 * 3600 + 10 * 60


def hash_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, **arrays):
    content = io.BytesIO()
    np.savez_compressed(content, **arrays)
    raw = content.getvalue()
    write_bytes_durable_no_clobber(path, raw)
    return hash_bytes(raw)


def run_arm(root, name, ids, initial, grad, base, deadline):
    z, m, v, best, best_z = (x[ids].copy() for x in initial)
    history, best_history, nonfinite = [], [], []
    for step in range(50, 301):
        if time.monotonic() >= deadline:
            return None
        loss, g = grad(z)
        improve = loss < best
        best[improve], best_z[improve] = loss[improve], z[improve]
        history.append(loss)
        best_history.append(best.copy())
        nonfinite.append(np.count_nonzero(~np.isfinite(g), axis=1))
        if step in (50, 82, 150, 300):
            extra = {"first_gradient": g} if step == 50 else {}
            save(root / f"{name}-{step}.npz", ids=ids, current=loss, gradient_nonfinite=nonfinite[-1],
                 **dict(zip(FIELDS, (z,m,v,best,best_z), strict=True)), **extra)
            print(name, step, flush=True)
        if step < 300:
            m, v, update = base.adam_direction(m, v, base.sanitize_grad(g), step + 1)
            z -= base.audition_lr(step + 1, 300) * update
    losses = np.asarray(history)
    minima = np.asarray(best_history)
    failures = np.asarray(nonfinite)
    digest = save(root / f"{name}-complete.npz", ids=ids, current=losses,
                  merit_history=minima, gradient_nonfinite=failures, best_logits=best_z)
    return dict(ids=ids, loss=losses, best=minima, gradient_nonfinite=failures, sha256=digest)


def compare(ref, other):
    index = {x:i for i,x in enumerate(other["ids"])}
    order = [index[x] for x in ref["ids"]]
    result = {}
    for field in ("loss", "best"):
        a, b = ref[field], other[field][:, order]
        af, bf = np.isfinite(a) & (a < 1000), np.isfinite(b) & (b < 1000)
        use = af & bf
        result[field] = dict(same_feasibility=bool(np.array_equal(af, bf)),
                             max_feasible_delta=float(np.abs(a[use] - b[use]).max(initial=0.)))
    return result


def main(root):
    import differometor_fast as dff
    import s2ft_base as base
    from skeleton_moves import make_grad_eval

    began = time.monotonic()
    jax.config.update("jax_enable_x64", True)
    checkpoint = root / "checkpoint.npz"
    cfg = json.loads((root / "input.json").read_bytes())
    assert hash_bytes(checkpoint.read_bytes()) == cfg["checkpoint_sha256"]
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,uuid,driver_version", "--format=csv,noheader"],
                                  text=True).strip()
    assert len(jax.devices()) == 1 and jax.devices()[0].platform == "gpu" and "A100" in gpu
    assert os.environ["XLA_FLAGS"] == "--xla_gpu_deterministic_ops=true"
    rt = dict(job_id=os.environ["SLURM_JOB_ID"], gpu=gpu, jax=jax.__version__,
              jaxlib=jax.lib.__version__, python=sys.version, flags=os.environ["XLA_FLAGS"],
              source_sha=os.environ["ROUTE_SOURCE_SHA"], cluster=os.environ["SLURM_CLUSTER_NAME"],
              environment_sha=hash_bytes(subprocess.check_output([sys.executable, "-m", "pip", "freeze"])), **cfg)
    write_json_durable_no_clobber(root / "runtime.json", rt)
    with np.load(checkpoint, allow_pickle=False) as receipt:
        initial = tuple(receipt[k] for k in FIELDS)
        audition, slope = receipt["audition"], receipt["slope"]
    assert initial[0].shape == (128, 187) and len(audition) == 16
    p = dff.make_fast_objective(cfg["seed"], kind="root", max_time=1e9)._problem
    assert p.topology_string == cfg["topology"]
    bounds = np.asarray(p.bounds)
    grad = make_grad_eval(p, bounds, 16)

    # make_grad_eval returns NumPy, which synchronizes accelerator evaluation.
    when = time.monotonic()
    grad(initial[0][:16])
    compile_seconds = time.monotonic() - when
    samples = []
    for left in np.tile(np.arange(0,128,16), 3):
        when = time.monotonic()
        grad(initial[0][left:left+16])
        samples.append(time.monotonic() - when)
    projected = 1.35 * max(samples) * 2761 + 600
    elapsed = time.monotonic()-began
    timing = dict(compile_seconds=compile_seconds, warm_chunk_seconds=samples, projected_seconds=projected,
                  cutoff_seconds=CUTOFF, elapsed_before_arms=elapsed, passes=projected+elapsed<=CUTOFF)
    write_json_durable_no_clobber(root / "timing.json", timing)
    print("warm timing", timing, flush=True)
    if not timing["passes"]:
        write_json_durable_no_clobber(root/"result.json", dict(rt, status="runtime_gate_failed", timing=timing))
        return
    arms = {}
    for key, ids in (("ordered-a", audition),("ordered-b", audition),
                     ("reversed", audition[::-1]),("canonical", np.arange(128))):
        arm = run_arm(root, key, ids, initial, grad, base, began+CUTOFF)
        if arm is None:
            write_json_durable_no_clobber(root/"result.json", dict(rt,status="incomplete", arms=list(arms)))
            return
        arms[key] = arm
    ref = arms["ordered-a"]
    parity = {k: compare(ref, a) for k,a in arms.items() if k != "ordered-a"}
    finite = all(not a["gradient_nonfinite"].any() for a in arms.values())
    passes = finite and all(v["same_feasibility"] and v["max_feasible_delta"] <= .001
                            for group in parity.values() for v in group.values())
    canonical = arms["canonical"]["best"][-1]
    result = dict(rt, status="completed", valid=passes, parity=parity, finite_gradients=finite,
                  hashes={k:a["sha256"] for k,a in arms.items()}, audition=audition.tolist(), slope=slope.tolist(),
                  canonical=[float(v) if np.isfinite(v) and v < 1000 else None for v in canonical],
                  seconds=time.monotonic()-began)
    write_json_durable_no_clobber(root/"result.json", result)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
