"""CPU benchmark of reference, v1 and the v2 variants (jit, after warmup).

All impls are compiled first, then timed interleaved (round-robin) so that machine
load affects them alike.  Records median/min wall time, XLA cost_analysis flops and
bytes (LAPACK custom calls excluded), memory_analysis temp bytes, and the analytic
complex multiply-adds of the core factorisations per point.
Usage: python bench_cpu.py [SEED] [--batches 1 4] [--impls ...] [--rounds 7]
-> results_bench_cpu_v2_SEED.json"""
import argparse, json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
from dfbench.problems.uifo.uifo_problem import UIFOProblem
import fastsim2 as F2, objective2 as O


def lu_cmuladds(prob):
    """Per point (50 sweep rows): dense n^3/3 for the systems each impl factorises
    (reference: q, q^H, ampl, freq; v1/v2d: q and shared ampl/freq Schur S) vs the
    static sparse LU of the same two S (v2)."""
    sizes = {}
    for name in ("q", "ampl"):
        a = getattr(prob, f"_{name}_arrays")
        jax.make_jaxpr(lambda z: F2.setup_state(dict(a), z, "sparse")["s"])(jnp.zeros(prob.n_params))
        sizes[name] = a["signal_matrix"].shape[0]
    sp = [v for k, v in F2._LU_PLANS.items() if k[0] == "sparse"]
    return dict(reference=50 * 2 * (sizes["q"] ** 3 // 3 + sizes["ampl"] ** 3 // 3),
                v1_dense_schur=50 * sum(lp.n ** 3 // 3 for lp in sp),
                v2_sparse=50 * sum(lp.flops for lp in sp),
                sparse_plans=[dict(n=lp.n, cmuladds=lp.flops, nnz_lu=lp.nnz, levels=lp.n_levels) for lp in sp])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("seed", nargs="?", type=int, default=1491006541)
    ap.add_argument("--batches", type=int, nargs="+", default=[1, 4])
    ap.add_argument("--impls", nargs="+", default=list(O.IMPLS))
    ap.add_argument("--rounds", type=int, default=7)
    args = ap.parse_args()
    prob = UIFOProblem(size=3, topology_seed=args.seed)
    rng = np.random.default_rng(0)
    rows = []
    for batch in args.batches:
        z = jnp.asarray(rng.normal(0, 2, (prob.n_params,) if batch == 1 else (batch, prob.n_params)))
        for mode in ("value", "value_and_grad"):
            comps = {}
            for name in args.impls:
                fn = O.IMPLS[name](prob)
                g = fn if mode == "value" else jax.value_and_grad(fn, has_aux=True)
                t0 = time.perf_counter()
                comp = jax.jit(g if batch == 1 else jax.vmap(g)).lower(z).compile()
                ca = comp.cost_analysis(); ca = ca[0] if isinstance(ca, (list, tuple)) else ca
                comps[name] = comp
                rows.append(dict(seed=args.seed, impl=name, mode=mode, batch=batch, compile_s=time.perf_counter() - t0,
                                 flops=float(ca.get("flops", float("nan"))), bytes_accessed=float(ca.get("bytes accessed", float("nan"))),
                                 temp_bytes=int(comp.memory_analysis().temp_size_in_bytes), times=[]))
                jax.block_until_ready(comp(z)); jax.block_until_ready(comp(z))
            mine = {r["impl"]: r for r in rows if r["mode"] == mode and r["batch"] == batch}
            for _ in range(args.rounds if batch == 1 else max(3, args.rounds // 2)):
                for name, comp in comps.items():
                    t = time.perf_counter(); jax.block_until_ready(comp(z)); mine[name]["times"].append(time.perf_counter() - t)
            for name in comps:
                r = mine[name]
                r.update(median_s=statistics.median(r["times"]), min_s=min(r["times"]))
                print(json.dumps({k: v for k, v in r.items() if k != "times"}), flush=True)
            del comps
    out = dict(device=str(jax.devices()[0]), jax=jax.__version__, load=os.getloadavg(),
               lu_cmuladds_per_point=lu_cmuladds(prob), rows=rows)
    with open(os.path.join(HERE, f"results_bench_cpu_v2_{args.seed}.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out["lu_cmuladds_per_point"]))
    for batch in args.batches:
        for mode in ("value", "value_and_grad"):
            line = [f"b{batch} {mode:15}"]
            for name in args.impls:
                r = next(x for x in rows if x["impl"] == name and x["mode"] == mode and x["batch"] == batch)
                line.append(f"{name} {r['median_s']*1e3:8.1f}ms {r['temp_bytes']/1e6:7.0f}MB")
            print(" | ".join(line))


if __name__ == "__main__":
    main()
