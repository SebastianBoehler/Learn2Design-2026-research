"""GPU benchmark: fast vs reference dfbench UIFO objective (x64, complex128).

Self-contained apart from this directory's modules (fastsim.py, linsys.py,
schur.py, objective.py) and an environment with dfbench 0.3.3 + differometor 0.0.5
+ jax[cuda].  Copy the whole fastsim/ directory and run, e.g.

    XLA_PYTHON_CLIENT_PREALLOCATE=false python bench_gpu.py --seed 1491006541 \
        --batches 1 8 16 32 --out results_bench_gpu.json

Each (impl, mode, batch) runs in its own subprocess so that peak device memory is
clean and an out-of-memory reference run does not kill the sweep.  Records: compile
time, median/min wall time after warmup, XLA cost_analysis flops / bytes accessed,
memory_analysis temp bytes, and device peak_bytes_in_use.  A numerical sanity
check (fast vs reference vs refined reference at a few points) runs first.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")
os.environ.setdefault("MPLCONFIGDIR", os.path.join(HERE, ".mpl"))


def build(seed):
    import jax
    jax.config.update("jax_enable_x64", True)
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    return UIFOProblem(size=3, topology_seed=seed)


def run_single(args):
    import jax
    import jax.numpy as jnp
    import numpy as np
    from objective import fast_objective, reference_objective

    prob = build(args.seed)
    fn = fast_objective(prob) if args.impl == "fast" else reference_objective(prob)
    g = (lambda z: fn(z)) if args.mode == "value" else jax.value_and_grad(fn, has_aux=True)
    f = jax.jit(g if args.batch == 1 else jax.vmap(g))
    shape = (prob.n_params,) if args.batch == 1 else (args.batch, prob.n_params)
    z = jnp.asarray(np.random.default_rng(0).normal(0.0, 2.0, shape))
    dev = jax.devices()[0]
    row = dict(seed=args.seed, impl=args.impl, mode=args.mode, batch=args.batch, device=str(dev),
               device_kind=getattr(dev, "device_kind", "?"), jax=jax.__version__)
    try:
        t0 = time.perf_counter()
        comp = f.lower(z).compile()
        row["compile_s"] = time.perf_counter() - t0
        ca = comp.cost_analysis()
        ca = ca[0] if isinstance(ca, (list, tuple)) else ca
        ma = comp.memory_analysis()
        row.update(flops=float(ca.get("flops", float("nan"))), bytes_accessed=float(ca.get("bytes accessed", float("nan"))),
                   temp_bytes=int(getattr(ma, "temp_size_in_bytes", -1)))
        for _ in range(args.warmup):
            jax.block_until_ready(comp(z))
        ts = []
        for _ in range(args.reps):
            t = time.perf_counter()
            jax.block_until_ready(comp(z))
            ts.append(time.perf_counter() - t)
        row.update(median_s=statistics.median(ts), min_s=min(ts), per_point_s=statistics.median(ts) / args.batch)
        stats = dev.memory_stats() or {}
        row["peak_bytes_in_use"] = int(stats.get("peak_bytes_in_use", -1))
    except Exception as exc:  # e.g. RESOURCE_EXHAUSTED
        row["error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
    print("ROW " + json.dumps(row), flush=True)


def run_check(seed, n_points=4):
    import jax
    import jax.numpy as jnp
    import numpy as np
    from objective import fast_objective, reference_objective, refined_reference_objective

    prob = build(seed)
    fns = {"ref": reference_objective(prob), "refin": refined_reference_objective(prob), "fast": fast_objective(prob)}
    vg = {k: jax.jit(jax.value_and_grad(f, has_aux=True)) for k, f in fns.items()}
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_points):
        z = jnp.asarray(rng.normal(0.0, 2.0, prob.n_params))
        r = {k: f(z) for k, f in vg.items()}
        row = {}
        for a, b in (("fast", "ref"), ("fast", "refin"), ("ref", "refin")):
            (la, aa), ga = r[a]
            (lb, ab), gb = r[b]
            row[f"{a}_vs_{b}_loss_rel"] = float(abs(la - lb) / abs(lb))
            row[f"{a}_vs_{b}_grad_rel"] = float(jnp.linalg.norm(ga - gb) / jnp.linalg.norm(gb))
            row[f"{a}_vs_{b}_feasible_equal"] = bool(aa["is_feasible"] == ab["is_feasible"])
        out.append(row)
    print("CHECK " + json.dumps(out), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1491006541)
    ap.add_argument("--batches", type=int, nargs="+", default=[1, 8, 16, 32])
    ap.add_argument("--modes", nargs="+", default=["value", "value_and_grad"])
    ap.add_argument("--impls", nargs="+", default=["reference", "fast"])
    ap.add_argument("--reps", type=int, default=10)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "results_bench_gpu.json"))
    ap.add_argument("--single", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--check-only", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--impl", default="fast", help=argparse.SUPPRESS)
    ap.add_argument("--mode", default="value", help=argparse.SUPPRESS)
    ap.add_argument("--batch", type=int, default=1, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.single:
        return run_single(args)
    if args.check_only:
        return run_check(args.seed)

    def sub(extra):
        cmd = [sys.executable, os.path.abspath(__file__), "--seed", str(args.seed), *extra]
        p = subprocess.run(cmd, capture_output=True, text=True)
        lines = [ln for ln in p.stdout.splitlines() if ln.startswith(("ROW ", "CHECK "))]
        if not lines:
            return {"error": (p.stderr or p.stdout)[-1000:], "cmd": extra}
        return json.loads(lines[-1].split(" ", 1)[1])

    result = {"seed": args.seed, "rows": []}
    if not args.no_check:
        result["check"] = sub(["--check-only"])
        print("check:", json.dumps(result["check"]), flush=True)
    for batch in args.batches:
        for mode in args.modes:
            for impl in args.impls:
                row = sub(["--single", "--impl", impl, "--mode", mode, "--batch", str(batch),
                           "--reps", str(args.reps), "--warmup", str(args.warmup)])
                result["rows"].append(row)
                print(json.dumps(row), flush=True)
                with open(args.out, "w") as fh:
                    json.dump(result, fh, indent=1)
    by = {(r.get("impl"), r.get("mode"), r.get("batch")): r for r in result["rows"]}
    print(f"\n{'batch':>5} {'mode':15} {'ref s':>9} {'fast s':>9} {'speedup':>8} {'ref peak GB':>11} {'fast peak GB':>12}")
    for batch in args.batches:
        for mode in args.modes:
            r, f = by.get(("reference", mode, batch), {}), by.get(("fast", mode, batch), {})
            rs, fs = r.get("median_s"), f.get("median_s")
            sp = f"{rs / fs:8.2f}" if rs and fs else "     n/a"
            print(f"{batch:>5} {mode:15} {rs or float('nan'):9.4f} {fs or float('nan'):9.4f} {sp} "
                  f"{r.get('peak_bytes_in_use', -1) / 1e9:11.2f} {f.get('peak_bytes_in_use', -1) / 1e9:12.2f}")


if __name__ == "__main__":
    main()
