"""CPU pilot: do embedded 3x3 donors give better size-4 starts than controls?

Not an S2fTX run (that needs ~10^5 evaluations; a CPU does ~2 size-4 evaluations per second).
It measures the first thing transfer must change, with S2fTX's own transplant, merit and Adam:

  arms   embed    v1 embedded at all 4 sub-block offsets (embed_library.py), n starts sampled
         shuffled the shuffled-donor v1 control, embedded the same way
         naive    v1 transplanted by key name only (what unmodified S2fTX does at size 4)
         random   uniform u starts (S2fTX's native screen base)
  step 1 value-evaluate n starts per arm: feasible fraction, best and top-k median merit
  step 2 Adam (LR 0.2 -> 0.02, S2fT clip) on each arm's top-k for --steps steps: best merit

Same topology, grid and optimizer seed for every arm; the arm's rng stream is derived from
(seed, arm), so arms never share draws. Writes one JSONL row per (topology, grid, arm).

    PYTHONPATH=<differometor-fast>/src python lab/transfer/size4/start_pilot.py \
        --topology-seed 123 --grid gravitune:supernova --out run_data/size4/pilot.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
import zlib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
FUSED2 = REPO / ".journal" / "day-review-20261011" / "fused2"
LIB = REPO / "run_data" / "size4" / "lib"
ARMS = {"embed": LIB / "endpoint_library-s4.json", "shuffled": LIB / "lib-v1-shuffled-s4.json",
        "naive": FUSED2 / "assets" / "endpoint_library.json", "random": None}


def build(topology_seed, grid, size, topology=None):
    import jax
    import jax.numpy as jnp
    import differometor_fast as dff
    from differometor.utils import sigmoid_bounding

    warnings.filterwarnings("ignore", message="differometor_fast is verified")
    extra = {"topology": topology} if topology else {}
    seed = None if topology else topology_seed  # dfbench takes exactly one of seed / topology
    prob = dff.make_fast_problem(seed, size=size, frequency_grid=grid, allow_unverified=True, **extra)
    b = jnp.asarray(prob.bounds)

    def f(z):
        loss, aux = prob.objective_function_aux(sigmoid_bounding(z, b))
        return loss, (aux["is_feasible"], aux["penalty"])

    value = jax.jit(jax.vmap(f))
    vgrad = jax.jit(jax.vmap(jax.value_and_grad(f, has_aux=True)))
    return prob, value, vgrad


def chunked(fn, z, chunk):
    outs = [fn(z[i:i + chunk]) for i in range(0, len(z), chunk)]
    import jax
    return jax.tree_util.tree_map(lambda *xs: np.concatenate([np.asarray(x) for x in xs]), *outs)


def starts(arm, n, keys, lb, ub, rng):
    import s2ft_base as B
    if ARMS[arm] is None:
        return B.logit_clip(rng.random((n, len(keys)))), None
    lib = B.load_library(ARMS[arm])
    pick = rng.choice(len(lib), size=min(n, len(lib)), replace=False)
    z = np.array([B.bounded_to_z(B.transplant(lib[i]["kv"], keys, lb, ub), lb, ub) for i in pick])
    return z, [lib[i]["topology"] for i in pick]


def run_arm(arm, a, prob, value, vgrad, keys):
    import s2ft_base as B
    rng = np.random.default_rng(zlib.crc32(f"{a.optimizer_seed}:{arm}".encode()))
    lb, ub = (np.asarray(v, float) for v in prob.bounds)
    t0 = time.perf_counter()
    z, _ = starts(arm, a.n_starts, keys, lb, ub, rng)
    loss, (feas, pen) = chunked(value, z, a.chunk)
    m0 = B.merit(loss, feas, pen)
    top = np.argsort(m0)[:a.top_k]
    zt, best = z[top].copy(), m0[top].copy()
    mom, vel = np.zeros_like(zt), np.zeros_like(zt)
    curve = []
    for t in range(1, a.steps + 1):
        (loss, (feas, pen)), g = chunked(vgrad, zt, a.chunk)
        best = np.minimum(best, B.merit(loss, feas, pen))
        mom, vel, d = B.adam_direction(mom, vel, B.sanitize_grad(np.asarray(g)), t)
        zt = zt - B.main_lr(t / a.steps) * d
        if t % 10 == 0 or t == a.steps:
            curve.append([t, float(best.min())])
    feasible = np.asarray(feas, bool)
    return dict(arm=arm, n_starts=int(len(z)), start_feasible_frac=float(np.mean(m0 < B.MERIT_OFFSET / 2)),
                start_best=float(m0.min()), start_topk_median=float(np.median(m0[top])),
                adam_best=float(best.min()), adam_topk_median=float(np.median(best)), curve=curve,
                final_feasible=int(feasible.sum()), seconds=time.perf_counter() - t0)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--topology", default=None, help="explicit topology string (seed is then a label)")
    ap.add_argument("--grid", default="dfbench:broadband")
    ap.add_argument("--size", type=int, default=4)
    ap.add_argument("--optimizer-seed", type=int, default=2026102001)
    ap.add_argument("--arms", nargs="+", default=list(ARMS))
    ap.add_argument("--n-starts", type=int, default=256)
    ap.add_argument("--top-k", type=int, default=8)
    ap.add_argument("--steps", type=int, default=100)
    ap.add_argument("--chunk", type=int, default=8)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    sys.path.insert(0, str(FUSED2))
    import s2ft_base as B
    prob, value, vgrad = build(a.topology_seed, a.grid, a.size, a.topology)
    keys = [B.pair_key(p) for p in prob.optimization_pairs]
    for arm in a.arms:
        row = dict(topology_seed=a.topology_seed, topology=a.topology, grid=a.grid, size=a.size, optimizer_seed=a.optimizer_seed,
                   n_params=len(keys), top_k=a.top_k, steps=a.steps, **run_arm(arm, a, prob, value, vgrad, keys))
        with open(a.out, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps({k: row[k] for k in ("topology_seed", "grid", "arm", "start_feasible_frac", "start_best",
                                              "start_topk_median", "adam_best", "seconds")}), flush=True)


if __name__ == "__main__":
    main()
