"""Staircase reads from saved query logs: how donor-free lanes move between loss shelves.

Four reads per run, all from the per-query log (no evaluator):
  reach     share of all starts whose best feasible loss is below 0 / -0.3 / -0.5 / -0.9 by query count,
            with the number of lanes still funded at that count (pruned lanes stay in the denominator);
  hazard    for 2,000-query windows from query 4,000 on: the gain of the window against the lane's
            median trust radius in the window before it;
  heritage  loss level at 4,000 queries against the final level, for lanes funded to 16,000 queries;
  spend     dead_share: share of the run's queries spent in windows that follow a window whose median
            trust radius is below 1e-4.

  .venv/bin/python -m lab.valley_next.transfer.staircase --cache CACHE --out OUT.json RUN_DIR [RUN_DIR ...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog

COUNTS = (250, 500, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000)
DEPTHS = (0.0, -0.3, -0.5, -0.9)
WINDOW = 2000
RADIUS_EDGES = (0.0, 1e-5, 1e-4, 1e-3, 1e-2, np.inf)
GAINS = (0.02, 0.05, 0.1)
LEVELS = ((-np.inf, -0.3, "deep"), (-0.3, 0.05, "low"), (0.05, 0.25, "shelf 0.1"), (0.25, 0.5, "shelf 0.4"),
          (0.5, np.inf, "above"))


def level(loss):
    return next(name for lo, hi, name in LEVELS if lo <= loss < hi)


def best_curve(lane):
    return np.minimum.accumulate(np.where(lane["feas"], lane["sens"], np.inf))


def at(lane, best, count):
    """Best feasible loss after ``count`` lane queries, or None if the lane was not funded that far."""
    if lane["n"][-1] < count:
        return None
    return float(best[np.searchsorted(lane["n"], count, side="right") - 1])


def windows(lane, best):
    """(previous-window median radius, gain, start query, queries) for each window from 2*WINDOW on."""
    n, rows = lane["n"], []
    for start in range(WINDOW, int(n[-1]) - WINDOW + 1, WINDOW):
        a, b, c = (np.searchsorted(n, q, side="right") for q in (start - WINDOW, start, start + WINDOW))
        if b - a < WINDOW // 4 or c - b < WINDOW // 4 or not np.isfinite(best[b - 1]):
            continue
        rows.append((float(np.median(lane["radius"][a:b])), float(best[b - 1] - best[c - 1]), start, int(c - b)))
    return rows


def analyse(run, cache):
    log = RunLog(run, cache)
    lanes = {k: log.lane(k) for k in sorted(log.bounds)}
    curves = {k: best_curve(v) for k, v in lanes.items()}
    total = int(sum(v["n"][-1] for v in lanes.values()))
    reach = []
    for count in COUNTS:
        values = [at(lanes[k], curves[k], count) for k in lanes]
        funded = [v for v in values if v is not None]
        if not funded:
            break
        reach.append(dict(queries=count, funded=len(funded), starts=len(lanes),
                          below={str(d): int(sum(v < d for v in funded)) for d in DEPTHS}))
    win = [(k, *w) for k in lanes for w in windows(lanes[k], curves[k])]
    hazard = []
    for lo, hi in zip(RADIUS_EDGES[:-1], RADIUS_EDGES[1:]):
        rows = [w for w in win if lo <= w[1] < hi and w[3] >= 2 * WINDOW]
        if rows:
            gains = np.array([w[2] for w in rows])
            hazard.append(dict(radius=[lo, hi if np.isfinite(hi) else None], windows=len(rows),
                               lanes=len({w[0] for w in rows}), median_gain=float(np.median(gains)),
                               share_gaining={str(g): float(np.mean(gains >= g)) for g in GAINS}))
    dead_queries = sum(w[4] for w in win if w[1] < 1e-4)
    heritage = {}
    for k in lanes:
        early, final = at(lanes[k], curves[k], 4000), at(lanes[k], curves[k], 16000)
        if final is None or not np.isfinite(early):
            continue
        row = heritage.setdefault(level(early), dict(lanes=0, final=[]))
        row["lanes"] += 1
        row["final"].append(float(curves[k][-1]))
    for row in heritage.values():
        row["ends_below_0"] = int(sum(v < 0 for v in row["final"]))
        row["ends_below_-0.3"] = int(sum(v < -0.3 for v in row["final"]))
        row["final"] = sorted(round(v, 3) for v in row["final"])
    drops = []
    for k, radius, gain, start, _ in win:
        if gain >= 0.1 and start >= 2 * WINDOW:
            drops.append(dict(lane=int(k), start_query=start, gain=round(gain, 3), radius_before=radius,
                              loss_before=round(at(lanes[k], curves[k], start), 3)))
    result = log.result
    return dict(run=f"{Path(run).parent.name}/{Path(run).name}", topology=result["topology"],
                starts=result["config"].get("starts") or "donors", lanes=len(lanes), best=result["best"],
                queries_total=total, reach=reach, hazard=hazard, heritage=heritage, drops=drops,
                dead_share=dead_queries / total,
                window=WINDOW)


def pooled(runs, starts):
    """Pool the hazard and heritage tables over runs with the same kind of start."""
    rows = [r for r in runs if (r["starts"] == "donors") == (starts == "donors")]
    hazard, heritage = {}, {}
    for r in rows:
        for h in r["hazard"]:
            key = json.dumps(h["radius"])
            item = hazard.setdefault(key, dict(radius=h["radius"], windows=0, gaining={str(g): 0. for g in GAINS}))
            item["windows"] += h["windows"]
            for g in GAINS:
                item["gaining"][str(g)] += h["share_gaining"][str(g)] * h["windows"]
        for name, h in r["heritage"].items():
            item = heritage.setdefault(name, dict(lanes=0, ends_below_0=0, **{"ends_below_-0.3": 0}))
            for key in item:
                item[key] += h[key]
    for item in hazard.values():
        item["share_gaining"] = {g: v / item["windows"] for g, v in item.pop("gaining").items()}
    return dict(runs=[r["run"] for r in rows], hazard=list(hazard.values()), heritage=heritage,
                dead_share=[r["dead_share"] for r in rows])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("runs", nargs="+", type=Path)
    a = p.parse_args(argv)
    runs = []
    for run in a.runs:
        runs.append(analyse(run, a.cache))
        r = runs[-1]
        print(r["run"], r["starts"], "best", round(r["best"], 3), "dead-radius share",
              round(r["dead_share"], 2), "drops", len(r["drops"]), flush=True)
    out = dict(window=WINDOW, levels=[[lo if np.isfinite(lo) else None, hi if np.isfinite(hi) else None, name]
                                      for lo, hi, name in LEVELS],
               pooled={k: pooled(runs, k) for k in ("uniform", "donors")}, runs=runs)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))
    for kind, pool in out["pooled"].items():
        print(kind, json.dumps(pool["hazard"]), json.dumps(pool["heritage"]))


if __name__ == "__main__":
    main()
