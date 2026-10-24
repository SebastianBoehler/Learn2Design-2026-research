"""Apply the predeclared O2 decision rule (docs/research/2026-10-20-o2-photonics-protocol.md).

    .venv-o2/bin/python -m lab.transfer.o2_photonics.analyze --runs lab/transfer/o2_photonics/runs/main \
        [--fine]   # also re-simulate every locked best design at 10 nm (about 40 s each)
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import numpy as np
from scipy.stats import binomtest

from . import problem as P

ARMS = ("cold", "restarts", "library", "shuffled")


def load(runs: str) -> dict:
    out = {}
    for f in glob.glob(os.path.join(runs, "*", "result.json")):
        r = json.load(open(f))
        out[(r["arm"], r["instance"], r["seed"])] = r
    return out


def ttl(r: dict) -> float:
    """Evaluations to lock, censored one past the budget."""
    return r["first_lock"]["evals"] if r["first_lock"] else r["settings"]["budget"] + 1  # chains.Tracker key


def paired(res: dict, a: str, b: str) -> dict:
    keys = sorted({(i, s) for (arm, i, s) in res if arm == a} & {(i, s) for (arm, i, s) in res if arm == b})
    da = np.array([ttl(res[(a, i, s)]) for i, s in keys])
    db = np.array([ttl(res[(b, i, s)]) for i, s in keys])
    wins, losses = int(np.sum(da < db)), int(np.sum(da > db))
    p = binomtest(wins, wins + losses, 0.5).pvalue if wins + losses else 1.0
    return {"pairs": len(keys), "wins": wins, "losses": losses, "ties": len(keys) - wins - losses, "p": float(p)}


def arm_stats(res: dict, arm: str) -> dict:
    rs = [r for (a, _, _), r in res.items() if a == arm]
    if not rs:
        return {"runs": 0}
    t = np.array([ttl(r) for r in rs])
    out = {"runs": len(rs), "lock_rate": float(np.mean([r["lock"] for r in rs])),
           "median_evals_to_lock": float(np.median(t)), "median_best": float(np.median([r["best"] for r in rs])),
           "median_elapsed_s": float(np.median([r["elapsed_s"] for r in rs]))}
    fine = [r.get("lock_10nm") for r in rs if r["lock"] and r.get("lock_10nm") is not None]
    if fine:
        out["survive_10nm"] = float(np.mean(fine))
    return out


def add_fine(res: dict, cache_path: str):
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    for key, r in res.items():
        if not r["lock"]:
            continue
        ck = "|".join(map(str, key))
        if ck not in cache:
            rho = P.unpack(r["design_hex"], r["shape"])
            factor = P.design_shape(10)[0] // rho.shape[0]  # 4 from the 40 nm grid, 2 from 20 nm
            cache[ck] = P.evaluate_design(P.upsample(rho, factor), *r["lam_nm"], grid_nm=10)["eval_metric"]
            json.dump(cache, open(cache_path, "w"))
        r["lock_10nm"] = cache[ck] >= 0


def decide(st: dict, pv: dict) -> dict:
    c, lib, sh = st["cold"], st["library"], st["shuffled"]
    budget_ok = max(st[a].get("lock_rate", 0) for a in ARMS) >= 0.5
    gain_lock = lib["lock_rate"] - c["lock_rate"]
    c1 = gain_lock >= 0.15 or (lib["median_evals_to_lock"] <= 0.5 * c["median_evals_to_lock"] and gain_lock >= 0)
    c2 = pv["library_vs_cold"]["p"] < 0.05 and pv["library_vs_cold"]["wins"] > pv["library_vs_cold"]["losses"]
    gain_sh = sh["lock_rate"] - c["lock_rate"]
    c3 = gain_sh <= 0.5 * max(gain_lock, 1e-9) and pv["library_vs_shuffled"]["p"] < 0.05 \
        and pv["library_vs_shuffled"]["wins"] > pv["library_vs_shuffled"]["losses"]
    lr = pv["library_vs_restarts"]
    c4 = lr["wins"] > lr["losses"] and lr["p"] < 0.05
    if not budget_ok:
        verdict = "budget too small: no arm locks on half the runs; do not read transfer"
    elif c1 and c2 and c3 and c4:
        verdict = "transfer supported"
    elif c1 and c2 and not c3:
        verdict = "donor statistics help (shuffled control comparable); not transfer"
    elif c1 and c2 and not c4:
        verdict = "audition helps; donors not shown to add over restarts"
    else:
        verdict = "transfer not supported"
    return {"c1_effect": c1, "c2_paired_vs_cold": c2, "c3_shuffled_control": c3, "c4_vs_restarts": c4,
            "budget_ok": budget_ok, "verdict": verdict}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--fine", action="store_true")
    a = ap.parse_args()
    res = load(a.runs)
    if a.fine:
        add_fine(res, os.path.join(a.runs, "fine_10nm_cache.json"))
    st = {arm: arm_stats(res, arm) for arm in ARMS}
    pv = {f"library_vs_{b}": paired(res, "library", b) for b in ("cold", "restarts", "shuffled")}
    pv["shuffled_vs_cold"] = paired(res, "shuffled", "cold")
    report = {"arms": st, "paired": pv}
    if all(st[x].get("runs") for x in ARMS):
        report["decision"] = decide(st, pv)
    json.dump(report, open(os.path.join(a.runs, "analysis.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
