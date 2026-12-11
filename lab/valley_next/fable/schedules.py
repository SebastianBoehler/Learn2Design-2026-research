"""Replay halving schedules on the 192-lane single-cut batch (b165), where every lane ran to 2,000
queries and the better half to about 20,000.

A schedule is a list of (queries, keep) cuts. Lanes are ranked by best feasible loss at each cut, as
the runner does. The replay is exact while every kept lane has logged queries at the cut; a schedule
that would keep a lane b165 dropped at 2,000 is reported as censored. The read is the final best of
the lanes a schedule keeps minus the best of all lanes that ran long (its selection regret); the
replay says nothing about what the freed queries would buy.

  .venv/bin/python -m lab.valley_next.fable.schedules --cache CACHE --out OUT.json BATCH_DIR
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog

SCHEDULES = {
    "stock 500/1k/2k/4k -> 12": [(500, 96), (1000, 48), (2000, 24), (4000, 12)],
    "one cut 2k -> 24": [(2000, 24)],
    "one cut 2k -> 12": [(2000, 12)],
    "2k -> 48, 4k -> 12": [(2000, 48), (4000, 12)],
    "2k -> 48, 4k -> 24, 8k -> 12": [(2000, 48), (4000, 24), (8000, 12)],
    "1k -> 96, 2k -> 24, 4k -> 12": [(1000, 96), (2000, 24), (4000, 12)],
    "random 12 of 192": None,
}


def run_schedule(log, cuts):
    lanes = sorted(log.bounds)
    length = {k: int(log.lane(k)["n"][-1]) for k in lanes}
    cost = 0
    previous = 0
    for queries, keep in cuts:
        if any(length[k] < queries for k in lanes):
            return None, None  # censored: a kept lane was not run this far
        cost += len(lanes) * (queries - previous)
        lanes = sorted(lanes, key=lambda k: (log.best_at(k, queries), k))[:keep]
        previous = queries
    if any(length[k] < 16000 for k in lanes):
        return None, None
    return float(min(log.best_at(k, 10 ** 9) for k in lanes)), cost


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("batch", type=Path)
    a = p.parse_args(argv)
    rng = np.random.default_rng(0)
    rows = []
    for run in sorted(d for d in a.batch.iterdir() if (d / "result.json").exists()):
        log = RunLog(run, a.cache)
        long_lanes = [k for k in sorted(log.bounds) if log.lane(k)["n"][-1] >= 16000]
        final = np.array([log.best_at(k, 10 ** 9) for k in long_lanes])
        row = dict(run=run.name, best=float(final.min()), schedules={})
        for name, cuts in SCHEDULES.items():
            if cuts is None:  # a random dozen of the lanes that ran long: selection without information
                value, cost = float(np.mean([rng.choice(final, 12, replace=False).min() for _ in range(2000)])), 0
            else:
                value, cost = run_schedule(log, cuts)
            row["schedules"][name] = dict(regret=None if value is None else value - row["best"], screening_queries=cost)
        rows.append(row)
    summary = {}
    for name in SCHEDULES:
        values = [r["schedules"][name]["regret"] for r in rows]
        seen = [v for v in values if v is not None]
        summary[name] = dict(runs=len(seen), censored=len(values) - len(seen),
                             mean_regret=float(np.mean(seen)) if seen else None,
                             max_regret=float(np.max(seen)) if seen else None,
                             screening_queries=rows[0]["schedules"][name]["screening_queries"])
        print(name, json.dumps(summary[name]), flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(summary=summary, runs=rows), indent=1))


if __name__ == "__main__":
    main()
