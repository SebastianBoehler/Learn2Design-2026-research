"""GPU benchmark: reference vs v1 vs v2 variants of the dfbench UIFO objective (x64).

Needs the whole fastsim/ directory (v1 modules one level up, v2 modules here) and an
environment with dfbench 0.3.3 + differometor 0.0.5 + jax[cuda].  Run from anywhere:

    XLA_PYTHON_CLIENT_PREALLOCATE=false python fastsim/v2/bench_gpu.py --seed 1491006541 \
        --batches 1 8 32 --out results_bench_gpu_v2.json

Impls: reference (dfbench/differometor), v1, v2d (v1 + no complex scatters, dense LU),
v2 (static sparse LU; on GPU the one-pass "elementwise" level form), v2c (same LU,
"concat" level form), v2r (sparse LU + dense pivoted root block).
Steps:
1. ``scatter`` micro-benchmark: complex128 scatter-add vs the same scatter on a float64
   (re, im) view vs a complex gather.  Tests the hypothesis that XLA:GPU serialises
   >64-bit scatters (the suspected cause of v1's 2.2 s on the A100).
2. numerical check of every impl vs the refined reference (4 points, value_and_grad).
3. every (impl, mode, batch) in its own subprocess (clean peak memory, OOM-safe):
   compile time, median/min wall time, cost_analysis, temp bytes, device peak, and a
   census of the GPU-optimised HLO (entry kernels, custom calls by target, while loops).
   ``--trace DIR`` also writes a jax.profiler trace of the timed calls.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
IMPLS = ["reference", "v1", "v2d", "v2", "v2c", "v2r"]


def build(seed):
    import jax
    jax.config.update("jax_enable_x64", True)
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    return UIFOProblem(size=3, topology_seed=seed)


def _timed(comp, args, warmup, reps):
    import jax
    for _ in range(warmup):
        jax.block_until_ready(comp(*args))
    ts = []
    for _ in range(reps):
        t = time.perf_counter()
        jax.block_until_ready(comp(*args))
        ts.append(time.perf_counter() - t)
    return statistics.median(ts), min(ts)


def hlo_census(comp):
    txt = comp.as_text()
    entry = txt[txt.index("ENTRY"):]
    entry = entry[: entry.index("\n}")]
    kinds = collections.Counter(m.group(1) for m in re.finditer(r" = [^ ]+ ([a-z\-]+)\(", entry))
    skip = ("parameter", "constant", "get-tuple-element", "tuple", "bitcast")
    return dict(entry_kernels=sum(v for k, v in kinds.items() if k not in skip), entry_kinds=dict(kinds.most_common(8)),
                while_total=len(re.findall(r" while\(", txt)),
                custom_targets=dict(collections.Counter(re.findall(r'custom_call_target="([^"]+)"', txt))))


def run_scatter(args):
    """c128 scatter-add vs float64-view scatter-add vs c128 gather, same indices."""
    import jax
    import jax.numpy as jnp
    import numpy as np
    jax.config.update("jax_enable_x64", True)
    rng = np.random.default_rng(0)
    out = []
    for n_idx in (1000, 10000, 70000):
        idx = jnp.asarray(rng.integers(0, 4000, n_idx))
        x = jnp.zeros((50, 4000), jnp.complex128)
        u = jnp.asarray(rng.normal(size=(50, n_idx)) + 1j * rng.normal(size=(50, n_idx)))
        fns = {
            "c128_scatter_add": lambda x, u: x.at[:, idx].add(u),
            "f64view_scatter_add": lambda x, u: jax.lax.complex(
                *jnp.moveaxis(jnp.stack([x.real, x.imag], -1).at[:, idx].add(jnp.stack([u.real, u.imag], -1)), -1, 0)),
            "c128_gather": lambda x, u: x[:, idx] + u,
        }
        for name, f in fns.items():
            comp = jax.jit(f).lower(x, u).compile()
            med, best = _timed(comp, (x, u), 2, 5)
            out.append(dict(op=name, n_idx=n_idx, median_s=med, min_s=best, while_total=hlo_census(comp)["while_total"]))
            print(json.dumps(out[-1]), flush=True)
    print("SCATTER " + json.dumps(out), flush=True)


def run_single(args):
    import jax
    import jax.numpy as jnp
    import numpy as np
    import objective2 as O

    prob = build(args.seed)
    fn = O.IMPLS[args.impl](prob)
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
                   temp_bytes=int(getattr(ma, "temp_size_in_bytes", -1)), **hlo_census(comp))
        if args.trace:
            _timed(comp, (z,), args.warmup, 1)
            with jax.profiler.trace(os.path.join(args.trace, f"{args.impl}_{args.mode}_b{args.batch}")):
                med, best = _timed(comp, (z,), 0, 3)
        med, best = _timed(comp, (z,), args.warmup, args.reps)
        row.update(median_s=med, min_s=best, per_point_s=med / args.batch)
        stats = dev.memory_stats() or {}
        row["peak_bytes_in_use"] = int(stats.get("peak_bytes_in_use", -1))
    except Exception as exc:  # e.g. RESOURCE_EXHAUSTED
        row["error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
    print("ROW " + json.dumps(row), flush=True)


def run_check(args, n_points=4):
    import jax
    import jax.numpy as jnp
    import numpy as np
    import objective2 as O

    prob = build(args.seed)
    fns = {"refin": O.refined_reference_objective(prob), **{k: O.IMPLS[k](prob) for k in args.impls}}
    vg = {k: jax.jit(jax.value_and_grad(f, has_aux=True)) for k, f in fns.items()}
    rng = np.random.default_rng(args.seed)
    out = []
    for _ in range(n_points):
        z = jnp.asarray(rng.normal(0.0, 2.0, prob.n_params))
        r = {k: f(z) for k, f in vg.items()}
        (lb, ab), gb = r["refin"]
        row = {}
        for k in args.impls:
            (la, aa), ga = r[k]
            row[f"{k}_loss_rel"] = float(abs(la - lb) / abs(lb))
            row[f"{k}_grad_rel"] = float(jnp.linalg.norm(ga - gb) / jnp.linalg.norm(gb))
            row[f"{k}_feasible_equal"] = bool(aa["is_feasible"] == ab["is_feasible"])
        out.append(row)
    print("CHECK " + json.dumps(out), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1491006541)
    ap.add_argument("--batches", type=int, nargs="+", default=[1, 8, 32])
    ap.add_argument("--modes", nargs="+", default=["value", "value_and_grad"])
    ap.add_argument("--impls", nargs="+", default=IMPLS)
    ap.add_argument("--reps", type=int, default=10)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--no-scatter", action="store_true")
    ap.add_argument("--trace", default="", help="directory for jax.profiler traces")
    ap.add_argument("--out", default=os.path.join(HERE, "results_bench_gpu_v2.json"))
    ap.add_argument("--single", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--check-only", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--scatter-only", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--impl", default="v2", help=argparse.SUPPRESS)
    ap.add_argument("--mode", default="value", help=argparse.SUPPRESS)
    ap.add_argument("--batch", type=int, default=1, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.single:
        return run_single(args)
    if args.check_only:
        return run_check(args)
    if args.scatter_only:
        return run_scatter(args)

    def sub(extra, tag):
        cmd = [sys.executable, os.path.abspath(__file__), "--seed", str(args.seed), "--impls", *args.impls, *extra]
        p = subprocess.run(cmd, capture_output=True, text=True)
        lines = [ln for ln in p.stdout.splitlines() if ln.startswith(tag + " ")]
        if not lines:
            return {"error": (p.stderr or p.stdout)[-1500:], "cmd": extra}
        return json.loads(lines[-1].split(" ", 1)[1])

    result = {"seed": args.seed, "rows": []}

    def save():
        with open(args.out, "w") as fh:
            json.dump(result, fh, indent=1)

    if not args.no_scatter:
        result["scatter"] = sub(["--scatter-only"], "SCATTER")
        print("scatter:", json.dumps(result["scatter"]), flush=True)
        save()
    if not args.no_check:
        result["check"] = sub(["--check-only"], "CHECK")
        print("check:", json.dumps(result["check"]), flush=True)
        save()
    for batch in args.batches:
        for mode in args.modes:
            for impl in args.impls:
                extra = ["--single", "--impl", impl, "--mode", mode, "--batch", str(batch),
                         "--reps", str(args.reps), "--warmup", str(args.warmup)] + (["--trace", args.trace] if args.trace else [])
                row = sub(extra, "ROW")
                result["rows"].append(row)
                print(json.dumps(row), flush=True)
                save()
    by = {(r.get("impl"), r.get("mode"), r.get("batch")): r for r in result["rows"]}
    print(f"\n{'batch':>5} {'mode':15} " + " ".join(f"{i:>10}" for i in args.impls) + "   (median s; kernels; peak GB)")
    for batch in args.batches:
        for mode in args.modes:
            rs = [by.get((i, mode, batch), {}) for i in args.impls]
            print(f"{batch:>5} {mode:15} " + " ".join(f"{r.get('median_s', float('nan')):10.4f}" for r in rs))
            print(f"{'':>21}" + " ".join(f"{r.get('entry_kernels', -1):10d}" for r in rs))
            print(f"{'':>21}" + " ".join(f"{r.get('peak_bytes_in_use', -1) / 1e9:10.2f}" for r in rs))


if __name__ == "__main__":
    main()
