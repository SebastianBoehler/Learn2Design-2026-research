"""CPU benchmark (proxy for GPU): reference vs fast dfbench UIFO objective.

Times jit-compiled value(+aux) and value_and_grad(+aux) at batch 1 and 4 after
warmup, and records XLA cost_analysis flops / bytes accessed and memory_analysis
temp bytes.  Usage: python bench_cpu.py [SEED] [BATCHES...]
"""
import json, os, statistics, sys, time
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
from dfbench.problems.uifo.uifo_problem import UIFOProblem
from objective import fast_objective, reference_objective


def compiled_stats(fn, z):
    comp = fn.lower(z).compile()
    ca = comp.cost_analysis()
    ca = ca[0] if isinstance(ca, (list, tuple)) else ca
    ma = comp.memory_analysis()
    return comp, dict(flops=float(ca.get("flops", float("nan"))), bytes_accessed=float(ca.get("bytes accessed", float("nan"))),
                      temp_bytes=int(getattr(ma, "temp_size_in_bytes", -1)),
                      arg_bytes=int(getattr(ma, "argument_size_in_bytes", -1)),
                      out_bytes=int(getattr(ma, "output_size_in_bytes", -1)))


def timeit(comp, z, reps):
    jax.block_until_ready(comp(z)); jax.block_until_ready(comp(z))  # warmup
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); jax.block_until_ready(comp(z)); ts.append(time.perf_counter() - t)
    return statistics.median(ts), min(ts)


def make(fn, mode, batch):
    g = (lambda z: fn(z)) if mode == "value" else jax.value_and_grad(fn, has_aux=True)
    return jax.jit(g if batch == 1 else jax.vmap(g))


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1491006541
    batches = [int(b) for b in sys.argv[2:]] or [1, 4]
    prob = UIFOProblem(size=3, topology_seed=seed)
    fns = {"reference": reference_objective(prob), "fast": fast_objective(prob)}
    rng = np.random.default_rng(0)
    rows = []
    for batch in batches:
        z = jnp.asarray(rng.normal(0, 2, (prob.n_params,) if batch == 1 else (batch, prob.n_params)))
        for mode in ("value", "value_and_grad"):
            for name, fn in fns.items():
                t0 = time.perf_counter()
                comp, st = compiled_stats(make(fn, mode, batch), z)
                compile_s = time.perf_counter() - t0
                med, best = timeit(comp, z, reps=5 if batch == 1 else 3)
                row = dict(seed=seed, impl=name, mode=mode, batch=batch, median_s=med, min_s=best, compile_s=compile_s, **st)
                rows.append(row); print(json.dumps(row), flush=True)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"results_bench_cpu_{seed}.json")
    with open(out, "w") as fh:
        json.dump(dict(device=str(jax.devices()[0]), jax=jax.__version__, rows=rows), fh, indent=1)
    for batch in batches:
        for mode in ("value", "value_and_grad"):
            r, f = [next(x for x in rows if x["impl"] == i and x["mode"] == mode and x["batch"] == batch) for i in ("reference", "fast")]
            print(f"batch {batch} {mode:15s} ref {r['median_s']:.3f}s fast {f['median_s']:.3f}s speedup {r['median_s']/f['median_s']:.2f}x "
                  f"flops {r['flops']:.3g}->{f['flops']:.3g} bytes {r['bytes_accessed']:.3g}->{f['bytes_accessed']:.3g} "
                  f"temp {r['temp_bytes']/1e6:.0f}MB->{f['temp_bytes']/1e6:.0f}MB")


if __name__ == "__main__":
    main()
