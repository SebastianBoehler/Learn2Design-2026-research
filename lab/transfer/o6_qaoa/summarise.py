"""Summarise the O6 campaign by the predeclared readouts (docs/research/2026-10-25-o6-qaoa-protocol.md).

    .venv/bin/python -m lab.transfer.o6_qaoa.summarise --runs <campaign/runs> \
        --reference <campaign/reference> --depth 8 --out <campaign/summary-p8.json>

Reference best per (test graph, depth) = minimum loss over the cold reference chains (landscape
run on the test graph, never an arm) and every campaign run, all arms pooled. Lock = best loss
<= lock_threshold(reference) within the budget. Evaluations-to-lock are censored at the budget
(RMST = mean censored evaluations). Effect sizes with instance-bootstrap CIs and paired sign
tests; no pass/fail rule.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from math import comb

import numpy as np

from .arms import ARMS
from .landscape import lock_threshold
from .optimize import first_hit

PAIRS = (("library", "cold"), ("library", "restarts"), ("library", "shuffled"), ("library", "interp"),
         ("library", "median"), ("shuffled", "cold"), ("restarts", "cold"), ("interp", "cold"), ("median", "cold"))


def sign_test(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n)


def boot_ci(per_instance: np.ndarray, rng, reps: int = 10_000) -> list[float]:
    if len(per_instance) == 0:
        return [float("nan"), float("nan")]
    idx = rng.integers(0, len(per_instance), (reps, len(per_instance)))
    means = per_instance[idx].mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def load(runs_root: str, reference_root: str | None, depth: int):
    paths = glob.glob(os.path.join(runs_root, f"p{depth}", "*", "t*", "s*", "result.json"))
    runs = [json.load(open(p)) for p in paths]
    ref = {}
    for r in runs:
        ref[r["instance"]] = min(ref.get(r["instance"], np.inf), r["best_loss"])
    if reference_root:
        for p in glob.glob(os.path.join(reference_root, f"ref-p{depth}-*.json")):
            for inst in json.load(open(p))["instances"]:
                if inst["spec"] in ref:
                    ref[inst["spec"]] = min(ref[inst["spec"]], inst["best"])
    return runs, ref


def cell_table(runs, ref) -> dict:
    """{(arm, instance, seed): (locked, censored evals, best ratio)}."""
    out = {}
    for r in runs:
        hit = first_hit(r["curve"], lock_threshold(ref[r["instance"]]))
        out[(r["arm"], r["instance"], r["seed"])] = (hit is not None, hit["evals"] if hit else r["budget"],
                                                     r["best_ratio"])
    return out


def contrast(table, a: str, b: str, instances, seeds, rng) -> dict:
    lock_d, ev_d, ratio_d, wins, losses = [], [], [], 0, 0
    for i in instances:
        cells = [(table[(a, i, s)], table[(b, i, s)]) for s in seeds if (a, i, s) in table and (b, i, s) in table]
        if not cells:
            continue
        lock_d.append(np.mean([x[0] for x, _ in cells]) - np.mean([y[0] for _, y in cells]))
        ev_d.append(np.mean([x[1] for x, _ in cells]) - np.mean([y[1] for _, y in cells]))
        ratio_d.append(np.mean([x[2] for x, _ in cells]) - np.mean([y[2] for _, y in cells]))
        wins += sum(x[1] < y[1] for x, y in cells)
        losses += sum(x[1] > y[1] for x, y in cells)
    lock_d, ev_d, ratio_d = map(np.array, (lock_d, ev_d, ratio_d))
    return {"instances": len(lock_d), "lock_diff": float(lock_d.mean()) if len(lock_d) else float("nan"),
            "lock_ci": boot_ci(lock_d, rng), "rmst_diff": float(ev_d.mean()) if len(ev_d) else float("nan"),
            "rmst_ci": boot_ci(ev_d, rng), "ratio_diff": float(ratio_d.mean()) if len(ratio_d) else float("nan"),
            "ratio_ci": boot_ci(ratio_d, rng), "wins": int(wins), "losses": int(losses),
            "sign_p": sign_test(wins, losses)}


def arm_summary(runs, table, arm: str) -> dict | None:
    rs = [r for r in runs if r["arm"] == arm]
    if not rs:
        return None
    cells = [table[(arm, r["instance"], r["seed"])] for r in rs]
    out = {"runs": len(rs), "lock": float(np.mean([c[0] for c in cells])),
           "rmst": float(np.mean([c[1] for c in cells])), "median_evals": float(np.median([c[1] for c in cells])),
           "mean_ratio": float(np.mean([c[2] for c in cells])),
           "per_size_lock": {str(n): float(np.mean([table[(arm, r["instance"], r["seed"])][0]
                                                    for r in rs if r["n"] == n])) for n in sorted({r["n"] for r in rs})}}
    if arm == "median":
        out["fixed_angle_ratio_unrefined"] = float(np.mean([1 - r["stages"]["median_loss"] for r in rs]))
    if arm == "interp":
        out["interp_start_ratio"] = float(np.mean([1 - r["stages"]["interp_start_loss"] for r in rs]))
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--runs", required=True)
    p.add_argument("--reference", default=None)
    p.add_argument("--depth", type=int, required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    rng = np.random.default_rng(0)
    runs, ref = load(a.runs, a.reference, a.depth)
    table = cell_table(runs, ref)
    instances, seeds = sorted(ref), sorted({r["seed"] for r in runs})
    arms = {arm: s for arm in ARMS if (s := arm_summary(runs, table, arm))}
    c = {f"{x}-{y}": contrast(table, x, y, instances, seeds, rng) for x, y in PAIRS if x in arms and y in arms}
    out = {"depth": a.depth, "arms": arms, "contrasts": c, "reference_best": ref, "instances": len(instances),
           "seeds": seeds}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    for arm, v in arms.items():
        print(f"{arm:9s} lock {v['lock']:.3f} RMST {v['rmst']:.0f} ratio {v['mean_ratio']:.5f} sizes {v['per_size_lock']}")
    for k, v in c.items():
        print(f"{k:18s} lock {v['lock_diff']:+.3f} {np.round(v['lock_ci'], 3)} RMST {v['rmst_diff']:+.0f} "
              f"ratio {v['ratio_diff']:+.5f} sign {v['wins']}/{v['losses']} p={v['sign_p']:.3g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
