"""Per-lane replay of a radius retirement rule, and the radius cut with lane age and level held fixed.

A lane is retired at the end of the first 2,000-query window (from query 4,000 on) whose median trust
radius is below ``--radius``. For each retired lane: the queries it received afterwards and the gain it
made afterwards (the regret of retiring it). One row per lane, so the count of independent
observations is the number of lanes. The second table compares windows with a radius below 1e-4 and
at or above 1e-3 inside the same cell of lane age and loss level.

  .venv/bin/python -m lab.valley_next.transfer.retire --cache CACHE --out OUT.json RUN_DIR [RUN_DIR ...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog
from lab.valley_next.transfer.staircase import WINDOW, at, best_curve, level, windows

AGES = ((4000, 8000), (8000, 16000), (16000, 32000), (32000, 10**9))


def replay(run, cache, radius):
    log = RunLog(run, cache)
    rows, cells = [], {}
    for k in sorted(log.bounds):
        lane = log.lane(k)
        best = best_curve(lane)
        win = [w for w in windows(lane, best) if w[2] >= 2 * WINDOW]
        first = next((w for w in win if w[0] < radius), None)
        if first is not None:
            stop = first[2]  # the quiet window is [stop - WINDOW, stop)
            before = at(lane, best, stop)
            rows.append(dict(lane=int(k), retired_at=stop, loss_at_retirement=before,
                             queries_after=int(lane["n"][-1] - stop), gain_after=float(before - best[-1])))
        for r, gain, start, _ in win:
            if r < 1e-4 or r >= 1e-3:
                age = next(f"{lo}-{hi if hi < 10**9 else ''}" for lo, hi in AGES if lo <= start < hi)
                key = (age, level(at(lane, best, start)), "frozen" if r < 1e-4 else "live")
                cell = cells.setdefault(key, dict(windows=0, lanes=set(), gain_002=0))
                cell["windows"] += 1
                cell["lanes"].add(int(k))
                cell["gain_002"] += int(gain >= 0.02)
    total = int(sum(log.lane(k)["n"][-1] for k in log.bounds))
    finals = {int(k): float(best_curve(log.lane(k))[-1]) for k in log.bounds}
    kept = finals | {r["lane"]: r["loss_at_retirement"] for r in rows}
    return dict(run=f"{Path(run).parent.name}/{Path(run).name}", starts=log.result["config"].get("starts") or "donors",
                queries_total=total, run_best=min(finals.values()), run_best_with_rule=min(kept.values()),
                retired=rows), cells


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--radius", type=float, default=1e-4)
    p.add_argument("runs", nargs="+", type=Path)
    a = p.parse_args(argv)
    runs, pooled = [], {}
    for run in a.runs:
        row, cells = replay(run, a.cache, a.radius)
        runs.append(row)
        gains = np.array([r["gain_after"] for r in row["retired"]])
        after = sum(r["queries_after"] for r in row["retired"])
        row["summary"] = dict(lanes_retired=len(gains), queries_freed_share=after / row["queries_total"],
                              gain_after_max=float(gains.max()) if len(gains) else None,
                              gain_after_median=float(np.median(gains)) if len(gains) else None,
                              lanes_gaining_002=int((gains >= 0.02).sum()),
                              run_best=row["run_best"], run_best_with_rule=row["run_best_with_rule"])
        print(row["run"], row["starts"], json.dumps(row["summary"]), flush=True)
        kind = "donors" if row["starts"] == "donors" else "uniform"
        for (age, lvl, state), cell in cells.items():
            item = pooled.setdefault((kind, age, lvl, state), dict(windows=0, lanes=0, gain_002=0))
            item["windows"] += cell["windows"]
            item["lanes"] += len(cell["lanes"])
            item["gain_002"] += cell["gain_002"]
    table = [dict(starts=k[0], age=k[1], level=k[2], radius=k[3], **v) for k, v in sorted(pooled.items())]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(radius=a.radius, window=WINDOW, runs=runs, matched=table), indent=1))
    for row in table:
        print(json.dumps(row))


if __name__ == "__main__":
    main()
