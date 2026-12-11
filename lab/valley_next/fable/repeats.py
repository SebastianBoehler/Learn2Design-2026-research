"""Is a lane's outcome a property of its start, or a random draw?

Several Round 4 batches share the same donor starts for lanes 0-47 (b158, b162, b163, b164, b165) and
differ only in schedule or in nothing at all (b162 repeats b158). Per topology this reports
  * when two identical runs first differ, per lane (queries until the loss differs by 1e-9 and 1e-3);
  * how well one run's lane value predicts the same lane in another run, at fixed lane queries;
  * the share of lane-to-lane variance that belongs to the start (intraclass correlation);
  * whether donor rank (lane number) predicts depth in the 192-lane batch.

  .venv/bin/python -m lab.valley_next.fable.repeats --cache CACHE --raw RAW_DIR --out OUT.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog
from lab.valley_next.fable.lanestats import spearman

SHARED = ("b158-i075-r4-fer", "b162-i075-r4-fer", "b163-i075-r4-fer", "b164-i075-r4-fer", "b165-i075-r4-fer")
CAP = 3.  # lanes without a feasible point count as this loss


def icc(table):
    """One-way intraclass correlation of a lanes x replicates table (rows with NaN dropped)."""
    table = table[np.isfinite(table).all(axis=1)]
    n, k = table.shape
    if n < 3 or k < 2:
        return None
    grand = table.mean()
    between = k * np.sum((table.mean(axis=1) - grand) ** 2) / (n - 1)
    within = np.sum((table - table.mean(axis=1, keepdims=True)) ** 2) / (n * (k - 1))
    return float((between - within) / (between + (k - 1) * within))


def divergence(a, b, lanes):
    """Lane queries until two runs of the same lane differ in loss by more than each threshold."""
    out = {"1e-9": [], "1e-3": []}
    for k in lanes:
        la, lb = a.lane(k)["loss"], b.lane(k)["loss"]
        m = min(len(la), len(lb))
        diff = np.abs(la[:m] - lb[:m])
        diff = np.where(np.isfinite(diff), diff, np.inf)
        for key, threshold in (("1e-9", 1e-9), ("1e-3", 1e-3)):
            hit = np.flatnonzero(diff > threshold)
            out[key].append(int(hit[0]) + 1 if len(hit) else m + 1)
    return {key: [float(np.quantile(v, q)) for q in (.1, .5, .9)] for key, v in out.items()}


def analyse(case, raw, cache):
    logs = {b: RunLog(raw / b / case, cache) for b in SHARED if (raw / b / case / "result.json").exists()}
    donors = {b: [(d["donor"], d["placed"]) for d in log.result["donors"][:48]] for b, log in logs.items()}
    same = all(v == donors[SHARED[0]] for v in donors.values())
    lanes = list(range(48))
    out = dict(case=case, batches=list(logs), same_starts=same)
    if "b158-i075-r4-fer" in logs and "b162-i075-r4-fer" in logs:
        out["identical_runs_diverge_at"] = divergence(logs[SHARED[0]], logs[SHARED[1]], lanes)
    out["by_queries"] = []
    for q in (100, 500, 2000):
        names = [b for b, log in logs.items() if all(log.lane(k)["n"][-1] >= q for k in lanes)]
        table = np.array([[min(logs[b].best_at(k, q), CAP) for b in names] for k in lanes])
        pairs = [spearman(table[:, i], table[:, j]) for i in range(len(names)) for j in range(i + 1, len(names))]
        out["by_queries"].append(dict(queries=q, replicates=names, icc=icc(table),
                                      spearman_pairs_mean=float(np.mean(pairs)) if pairs else None,
                                      lane_sd_between=float(table.mean(axis=1).std(ddof=1)),
                                      lane_sd_within=float(np.sqrt(np.mean(table.var(axis=1, ddof=1)))) if len(names) > 1 else None))
    wide = logs.get("b165-i075-r4-fer")
    if wide is not None:
        numbers = sorted(wide.bounds)
        at = np.array([min(wide.best_at(k, 2000), CAP) for k in numbers])
        final = {k: wide.best_at(k, 10 ** 9) for k in wide.events("finalists")[0]["lanes"]}
        top = sorted(final, key=final.get)[:10]
        out["donor_rank"] = dict(spearman_lane_number_vs_best_at_2000=spearman(numbers, at),
                                 mean_best_at_2000_by_quarter=[float(at[i:i + 48].mean()) for i in range(0, 192, 48)],
                                 best_at_2000_by_quarter=[float(at[i:i + 48].min()) for i in range(0, 192, 48)],
                                 winner_lane=top[0], top10_final_lanes=top,
                                 top10_from_lanes_48_plus=int(sum(k >= 48 for k in top)))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--raw", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    cases = sorted(d.name for d in (a.raw / SHARED[0]).iterdir() if (d / "result.json").exists())
    rows = [analyse(case, a.raw, a.cache) for case in cases]
    mean = lambda values: float(np.mean([v for v in values if v is not None]))
    summary = dict(
        same_starts=all(r["same_starts"] for r in rows),
        diverge_1e9_q50=mean([r["identical_runs_diverge_at"]["1e-9"][1] for r in rows]),
        diverge_1e3_q10_50_90=[mean([r["identical_runs_diverge_at"]["1e-3"][i] for r in rows]) for i in range(3)],
        by_queries=[dict(queries=q["queries"], replicates=len(q["replicates"]),
                         icc=mean([r["by_queries"][i]["icc"] for r in rows]),
                         spearman=mean([r["by_queries"][i]["spearman_pairs_mean"] for r in rows]),
                         sd_between=mean([r["by_queries"][i]["lane_sd_between"] for r in rows]),
                         sd_within=mean([r["by_queries"][i]["lane_sd_within"] for r in rows]))
                    for i, q in enumerate(rows[0]["by_queries"])],
        donor_rank_spearman=mean([r["donor_rank"]["spearman_lane_number_vs_best_at_2000"] for r in rows]),
        mean_best_at_2000_by_quarter=np.mean([r["donor_rank"]["mean_best_at_2000_by_quarter"] for r in rows], axis=0).tolist(),
        best_at_2000_by_quarter=np.mean([r["donor_rank"]["best_at_2000_by_quarter"] for r in rows], axis=0).tolist(),
        winners_from_lanes_48_plus=int(sum(r["donor_rank"]["winner_lane"] >= 48 for r in rows)),
        top10_from_lanes_48_plus=mean([r["donor_rank"]["top10_from_lanes_48_plus"] for r in rows]))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(summary=summary, cases=rows), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
