"""Summarise the O4 campaign by the predeclared rule (docs/research/2026-10-21-o4-esqueranto-protocol.md).

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.summarise --runs <campaign/runs> \
        --reference <campaign/reference> --out <campaign/summary.json>

Reference best per test instance = minimum penalised loss over the cold reference
(landscape run on the test instance) and every faithful campaign design, all arms. Lock =
best loss <= lock_threshold(reference) within the budget, with a faithful best design.
Evaluations-to-lock are censored at the budget (RMST = mean censored evaluations).
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from math import comb

import numpy as np

from .landscape import lock_threshold
from .optimize import first_hit

ARMS = ("cold", "restarts", "library", "shuffled")


def sign_test(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n)


def boot_ci(per_instance: np.ndarray, rng, reps: int = 10_000) -> list[float]:
    idx = rng.integers(0, len(per_instance), (reps, len(per_instance)))
    means = per_instance[idx].mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def load(runs_root: str, reference_root: str | None):
    runs = [json.load(open(p)) for p in glob.glob(os.path.join(runs_root, "*", "t*", "s*", "result.json"))]
    ref = {}
    for r in runs:
        if r["inspection"]["faithful"]:
            ref[r["instance"]] = min(ref.get(r["instance"], np.inf), r["best_loss"])
    if reference_root:
        for p in glob.glob(os.path.join(reference_root, "*.json")):
            for inst in json.load(open(p))["instances"]:
                ref[inst["spec"]] = min(ref.get(inst["spec"], np.inf), inst["best"])
    return runs, ref


def cell_table(runs, ref, budget_key="budget"):
    """{(arm, instance, seed): (locked, censored evals)}."""
    out = {}
    for r in runs:
        th = lock_threshold(ref[r["instance"]])
        hit = first_hit(r["curve"], th) if r["inspection"]["faithful"] else None
        out[(r["arm"], r["instance"], r["seed"])] = (hit is not None, hit["evals"] if hit else r[budget_key])
    return out


def contrast(table, a: str, b: str, instances, seeds, rng) -> dict:
    lock_d, ev_d, wins, losses = [], [], 0, 0
    for i in instances:
        la, lb, ea, eb = [], [], [], []
        for s in seeds:
            if (a, i, s) not in table or (b, i, s) not in table:
                continue
            (xa, va), (xb, vb) = table[(a, i, s)], table[(b, i, s)]
            la.append(xa), lb.append(xb), ea.append(va), eb.append(vb)
            wins += va < vb
            losses += va > vb
        if la:
            lock_d.append(np.mean(la) - np.mean(lb))
            ev_d.append(np.mean(ea) - np.mean(eb))
    lock_d, ev_d = np.array(lock_d), np.array(ev_d)
    return {"lock_diff": float(lock_d.mean()), "lock_ci": boot_ci(lock_d, rng),
            "rmst_diff": float(ev_d.mean()), "rmst_ci": boot_ci(ev_d, rng),
            "wins": int(wins), "losses": int(losses), "sign_p": sign_test(wins, losses)}


def decide(arms: dict, c: dict) -> str:
    lib, cold = arms["library"], arms["cold"]
    gain = lib["lock"] - cold["lock"]
    c1 = (gain >= 0.15 and c["library-cold"]["lock_ci"][0] > 0) or \
         (lib["median_evals"] <= 0.5 * cold["median_evals"] and lib["lock"] >= cold["lock"])
    c2 = c["library-cold"]["sign_p"] < 0.05 and c["library-cold"]["wins"] > c["library-cold"]["losses"]
    sh_gain = arms["shuffled"]["lock"] - cold["lock"]
    c3 = sh_gain <= 0.5 * gain and c["library-shuffled"]["sign_p"] < 0.05 and \
        c["library-shuffled"]["wins"] > c["library-shuffled"]["losses"]
    c4 = c["library-restarts"]["lock_ci"][0] > 0 or (
        c["library-restarts"]["sign_p"] < 0.05 and c["library-restarts"]["wins"] > c["library-restarts"]["losses"])
    if cold["lock"] >= 0.9:
        return "cold locks >= 0.9: single-basin at this size, transfer cannot show"
    if max(a["lock"] for a in arms.values()) < 0.5:
        return "no arm locks on most runs: budget too small, transfer not read"
    if c1 and c2 and c3 and c4:
        return "transfer supported"
    if c1 and c2 and not c3:
        return "donor value statistics help (shuffled comparable): not transfer"
    if c1 and c2 and not c4:
        return "audition/multi-start helps (library ~ restarts): not transfer"
    return "transfer not supported"


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--runs", required=True)
    p.add_argument("--reference", default=None)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    rng = np.random.default_rng(0)
    runs, ref = load(a.runs, a.reference)
    table = cell_table(runs, ref)
    instances = sorted(ref)
    seeds = sorted({r["seed"] for r in runs})
    arms = {}
    for arm in ARMS:
        rs = [r for r in runs if r["arm"] == arm]
        cells = [table[(arm, r["instance"], r["seed"])] for r in rs]
        if not cells:
            continue
        ins = [r["inspection"] for r in rs]
        arms[arm] = {"runs": len(rs), "lock": float(np.mean([c[0] for c in cells])),
                     "rmst": float(np.mean([c[1] for c in cells])),
                     "median_evals": float(np.median([c[1] for c in cells])),
                     "lock_f099": float(np.mean([i["fidelity"] >= 0.99 and i["faithful"] for i in ins])),
                     "faithful": float(np.mean([i["faithful"] for i in ins])),
                     "median_prob": float(np.median([i["prob"] for i in ins])),
                     "median_fidelity_eta": float(np.median([i["fidelity_eta0.95"] for i in ins])),
                     "per_kind_lock": {k: float(np.mean([table[(arm, r["instance"], r["seed"])][0]
                                                         for r in rs if r["kind"] == k]))
                                       for k in sorted({r["kind"] for r in rs})}}
    pairs = [("library", "cold"), ("library", "restarts"), ("library", "shuffled"),
             ("shuffled", "cold"), ("restarts", "cold")]
    c = {f"{x}-{y}": contrast(table, x, y, instances, seeds, rng) for x, y in pairs if x in arms and y in arms}
    out = {"arms": arms, "contrasts": c, "reference_best": ref, "instances": len(instances),
           "seeds": seeds, "reading": decide(arms, c) if len(arms) == 4 else "incomplete"}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    for arm, v in arms.items():
        print(f"{arm:9s} lock {v['lock']:.3f} RMST {v['rmst']:.0f} faithful {v['faithful']:.2f} "
              f"P {v['median_prob']:.1e} kinds {v['per_kind_lock']}")
    for k, v in c.items():
        print(f"{k:18s} lock {v['lock_diff']:+.3f} {np.round(v['lock_ci'], 3)} "
              f"RMST {v['rmst_diff']:+.0f} sign {v['wins']}/{v['losses']} p={v['sign_p']:.3g}")
    print("reading:", out["reading"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
