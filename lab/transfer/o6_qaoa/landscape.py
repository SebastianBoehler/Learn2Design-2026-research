"""Landscape gate: many independent cold Adam chains per graph and depth, run to convergence.

    .venv/bin/python -m lab.transfer.o6_qaoa.landscape --family archive --count 6 --depth 8 \
        --chains 32 --steps 2000 --out <gate.json>

Per instance: every chain's best loss (1 - approximation ratio), the best found, and the
cold-start probability p that a single chain ends within the lock tolerance of the best
(`lock_threshold`); p at alternative tolerances (sensitivity); a histogram of chain ratios.
Gate (protocol): run a depth only where cold chains rarely reach the best basin (p <= ~0.3).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

from .instances import ARCHIVE_SEED0, TEST_SEED0, archive_specs, instance, test_specs
from .optimize import Engine, Tracker
from .qaoa import random_angles, use_float64

TOL_REL, TOL_ABS = 0.02, 1e-4
SENSITIVITY = ((0.005, 1e-5), (0.02, 1e-4), (0.1, 1e-4))
LR = 0.01


def lock_threshold(best_loss: float, rel: float = TOL_REL, abs_: float = TOL_ABS) -> float:
    """Lock = loss within 2 % (relative) + 1e-4 (absolute) of the best known; at loss 0.05 that is
    an approximation-ratio gap of 0.0011."""
    return (1.0 + rel) * best_loss + abs_


def chains_to_convergence(spec: str, p: int, chains: int, steps: int, seed: int, lr: float = LR) -> dict:
    eng = Engine(instance(spec), p, lr=lr)
    tr = Tracker(budget=chains * steps)
    x0 = random_angles(np.random.default_rng(seed), chains, p)
    _, last, best, best_x = eng.adam(x0, steps, tr)
    k = int(np.argmin(best))
    return {"best_loss": best.tolist(), "end_loss": last.tolist(), "wall_s": tr.finish(),
            "compile_s": eng.compile_s, "best_x": best_x[k].tolist(), "seed": seed}


def summarise(best: np.ndarray) -> dict:
    b = float(np.min(best))
    th = lock_threshold(b)
    ratios = 1.0 - best
    edges = np.round(np.arange(0.70, 1.0001, 0.01), 2)
    hist, _ = np.histogram(ratios, bins=edges)
    return {"best": b, "best_ratio": 1.0 - b, "threshold": th, "p": float(np.mean(best <= th)),
            "p_sensitivity": {f"rel{r}_abs{a}": float(np.mean(best <= lock_threshold(b, r, a)))
                              for r, a in SENSITIVITY},
            "distinct_ratio_levels": int(len(np.unique(np.round(ratios, 4)))),
            "ratio_quantiles": dict(zip(("q10", "q50", "q90"), np.quantile(ratios, [0.1, 0.5, 0.9]).tolist())),
            "hist_ratio_edges": edges.tolist(), "hist": hist.tolist()}


def dump(a, rows: list[dict]) -> dict:
    ps = np.array([r["p"] for r in rows])
    out = {"depth": a.depth, "family": a.family, "chains": a.chains, "steps": a.steps, "lr": a.lr,
           "tolerance": {"rel": TOL_REL, "abs": TOL_ABS}, "instances": rows,
           "p_median": float(np.median(ps)), "frac_p_le_0.3": float(np.mean(ps <= 0.3))}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out + ".tmp", "w") as f:
        json.dump(out, f)
    os.replace(a.out + ".tmp", a.out)
    return out


def main(argv=None) -> int:
    pa = argparse.ArgumentParser()
    pa.add_argument("--family", required=True, help="archive | test (campaign test graphs = stage-A references)")
    pa.add_argument("--count", type=int, default=6)
    pa.add_argument("--start", type=int, default=0)
    pa.add_argument("--shard-size", type=int, default=None)
    pa.add_argument("--sizes", default=None, help="only these n, e.g. 12,14")
    pa.add_argument("--depth", type=int, required=True)
    pa.add_argument("--chains", type=int, default=32)
    pa.add_argument("--steps", type=int, default=2000)
    pa.add_argument("--lr", type=float, default=LR)
    pa.add_argument("--out", required=True)
    a = pa.parse_args(argv)
    use_float64()
    rows = json.load(open(a.out))["instances"] if os.path.exists(a.out) else []
    have = {r["spec"] for r in rows}
    seed0 = TEST_SEED0 if a.family == "test" else ARCHIVE_SEED0
    specs = test_specs(a.count) if a.family == "test" else archive_specs(a.count)
    stop = len(specs) if a.shard_size is None else min(len(specs), a.start + a.shard_size)
    sizes = None if a.sizes is None else {int(s) for s in a.sizes.split(",")}
    for i in range(a.start, stop):
        spec = specs[i]
        if spec in have or (sizes and instance(spec)["n"] not in sizes):
            continue
        t = time.time()
        r = chains_to_convergence(spec, a.depth, a.chains, a.steps, seed=5_000_000 + 100 * (seed0 + i) + a.depth,
                                  lr=a.lr)
        r.update(summarise(np.asarray(r["best_loss"])), spec=spec, maxcut=instance(spec)["maxcut"])
        rows.append(r)
        dump(a, rows)  # after every instance: resumable
        print(f"p={a.depth} {spec}: best ratio {r['best_ratio']:.5f} p_lock={r['p']:.2f} "
              f"q50={r['ratio_quantiles']['q50']:.4f} levels={r['distinct_ratio_levels']} "
              f"{time.time() - t:.0f}s", flush=True)
    out = dump(a, rows)
    print(f"depth {a.depth}: median p {out['p_median']:.2f}; fraction with p <= 0.3: {out['frac_p_le_0.3']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
