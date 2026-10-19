"""health.screen over the parity topologies (random seeds + design topologies with their
real design points as extra screen points).  One JSON line per topology; resumable.

    python screen_all.py --out results_screen.jsonl [--shard i/n] [--random-seeds 50]
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fastobj  # noqa: E402,F401

import numpy as np  # noqa: E402

import health  # noqa: E402
import parity  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--random-seeds", type=int, default=50)
    ap.add_argument("--seed-base", type=int, default=20261017)
    ap.add_argument("--extra-seeds", type=int, nargs="*", default=[1491006541, 1, 42, 7, 2026])
    ap.add_argument("--designs", default=os.path.join(HERE, "designs", "designs.jsonl"))
    ap.add_argument("--n-random", type=int, default=4)
    ap.add_argument("--n-edge", type=int, default=4)
    ap.add_argument("--design-topos", type=int, default=0, help="depth-stratified subset (0: all)")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", default=os.path.join(HERE, "results_screen.jsonl"))
    a = ap.parse_args()
    import jax
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    rng = np.random.default_rng(a.seed_base)
    seeds = list(a.extra_seeds) + [int(s) for s in rng.integers(0, 2**31 - 1, a.random_seeds)]  # = parity.py
    designs = parity.load_designs(a.designs, 0, a.design_topos)
    jobs = [(s, None) for s in seeds] + [(t, [d["best_bounded"] for d in ds]) for t, ds in sorted(designs.items())]
    i, n = (int(v) for v in a.shard.split("/"))
    done = {json.loads(l)["seed"] for l in open(a.out)} if os.path.exists(a.out) else set()
    for seed, xs in jobs[i::n]:
        if seed in done:
            continue
        t0 = time.perf_counter()
        try:
            rep = health.screen(UIFOProblem(size=3, topology_seed=seed), a.n_random, a.n_edge, xs)
        except Exception as exc:
            rep = dict(error=f"{type(exc).__name__}: {exc}"[:500])
        rep.update(seed=seed, design_points=0 if xs is None else len(xs), seconds=time.perf_counter() - t0,
                   backend=jax.default_backend())
        with open(a.out, "a") as fh:
            fh.write(json.dumps(rep) + "\n")
        print(json.dumps({k: rep.get(k) for k in ("seed", "ok", "share_core", "backward", "forward_vs_dense", "max_growth",
                                                   "min_rel_pivot", "seconds")}), flush=True)
    rows = [json.loads(l) for l in open(a.out)]
    flagged = [r["seed"] for r in rows if not r.get("ok")]
    noshare = [r["seed"] for r in rows if r.get("share_core") is False]
    print("SUMMARY " + json.dumps(dict(n=len(rows), flagged_dense_fallback=flagged, share_core_false=noshare,
                                       backward_max=max(r.get("backward", np.inf) for r in rows),
                                       growth_max=max(r.get("max_growth", np.inf) for r in rows))), flush=True)


if __name__ == "__main__":
    main()
