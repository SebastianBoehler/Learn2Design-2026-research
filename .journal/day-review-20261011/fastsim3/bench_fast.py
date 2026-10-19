"""Throughput of the installed cores through the real Objective path (z space, vmap
value_and_grad_aux), each config in its own subprocess (clean memory, OOM-safe).

    XLA_PYTHON_CLIENT_PREALLOCATE=false python bench_fast.py --seed 1491006541 --batches 8 32 \
        --configs differometor root:3 root:0 root:3:2 dense:3 --out results_bench_fast_gpu.json
config = differometor | KIND:CARRIER_REFINE[:CORE_REFINE]   (KIND in root, sparse, dense)
"""
import argparse, json, os, statistics, subprocess, sys, time

os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def single(seed, config, batch, reps):
    import fastobj  # noqa: F401
    import jax, jax.numpy as jnp, numpy as np
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    from differometor.utils import sigmoid_bounding
    prob = UIFOProblem(size=3, topology_seed=seed)
    if config != "differometor":
        kind, refine, *core = config.split(":")
        fastobj.install_fast_core(prob, kind, carrier_refine=int(refine), core_refine=int(core[0]) if core else 0)
    b = jnp.asarray(prob.bounds)
    f = jax.jit(jax.vmap(jax.value_and_grad(lambda z: prob.objective_function_aux(sigmoid_bounding(z, b)), has_aux=True)))
    z = jnp.asarray(np.random.default_rng(0).normal(0, 2, (batch, prob.n_params)))
    row = dict(seed=seed, config=config, batch=batch, device=str(jax.devices()[0]))
    try:
        t = time.perf_counter(); jax.block_until_ready(f(z)); row["first_call_s"] = time.perf_counter() - t
        ts = []
        for _ in range(reps):
            t = time.perf_counter(); jax.block_until_ready(f(z)); ts.append(time.perf_counter() - t)
        row.update(median_s=statistics.median(ts), min_s=min(ts), evals_per_s=batch / statistics.median(ts))
        st = jax.devices()[0].memory_stats() or {}
        row["peak_bytes_in_use"] = int(st.get("peak_bytes_in_use", -1))
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {str(exc)[:300]}"
    print("ROW " + json.dumps(row), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1491006541)
    ap.add_argument("--batches", type=int, nargs="+", default=[8, 32])
    ap.add_argument("--configs", nargs="+", default=["differometor", "root:3", "root:0", "root:3:2", "dense:3"])
    ap.add_argument("--reps", type=int, default=10)
    ap.add_argument("--out", default=os.path.join(HERE, "results_bench_fast.json"))
    ap.add_argument("--single", nargs=2, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.single:
        return single(a.seed, a.single[0], int(a.single[1]), a.reps)
    rows = []
    for batch in a.batches:
        for c in a.configs:
            p = subprocess.run([sys.executable, __file__, "--seed", str(a.seed), "--reps", str(a.reps), "--single", c, str(batch)],
                               capture_output=True, text=True)
            ln = [x for x in p.stdout.splitlines() if x.startswith("ROW ")]
            rows.append(json.loads(ln[-1][4:]) if ln else dict(config=c, batch=batch, error=(p.stderr or p.stdout)[-800:]))
            print(json.dumps(rows[-1]), flush=True)
            with open(a.out, "w") as fh:
                json.dump(rows, fh, indent=1)


if __name__ == "__main__":
    main()
