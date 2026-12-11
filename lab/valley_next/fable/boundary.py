"""Do VALLEY's rejected trials come from the power limit?

For every trial the log gives the trial's sensitivity loss, penalty and feasibility, and whether it
was accepted. Rebuilding the incumbent (the last accepted trial) splits each trial's loss change into
a sensitivity part and a penalty part. The read per lane-query bin:
  * how trials split by (incumbent feasible?, trial feasible?) and the rejection rate of each class;
  * among rejected trials that left the feasible set: how often the sensitivity itself improved
    (the model was right about the physics and the penalty kink alone rejected the step).

  .venv/bin/python -m lab.valley_next.fable.boundary --cache CACHE --out OUT.json BATCH_DIR [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog
from lab.valley_next.fable.lanestats import BINS

CLASSES = ("in_in", "in_out", "out_in", "out_out")


def trial_table(lane):
    """Per trial: incumbent feasibility, trial feasibility, acceptance and the two loss changes."""
    trial = lane["kind"] == 1
    moved = (lane["kind"] == 0) | (trial & (lane["acc"] == 1))  # rows that become the incumbent
    index = np.where(moved, np.arange(len(moved)), -1)
    incumbent = np.maximum.accumulate(index)
    incumbent = np.concatenate([[-1], incumbent[:-1]])[trial]  # incumbent before each trial
    rows = np.flatnonzero(trial)
    ok = incumbent >= 0
    rows, incumbent = rows[ok], incumbent[ok]
    return dict(n=lane["n"][rows], accepted=lane["acc"][rows] == 1,
                inc_feasible=lane["feas"][incumbent], feasible=lane["feas"][rows],
                d_sens=lane["sens"][rows] - lane["sens"][incumbent],
                d_pen=lane["pen"][rows] - lane["pen"][incumbent], inc_pen=lane["pen"][incumbent],
                radius=lane["radius"][rows])


def classify(table):
    return np.where(table["inc_feasible"], np.where(table["feasible"], 0, 1), np.where(table["feasible"], 2, 3))


def analyse(run, cache, lanes="finalists"):
    log = RunLog(run, cache)
    events = log.events("finalists")
    chosen = events[0]["lanes"] if lanes == "finalists" and events else sorted(log.bounds)
    tables = [trial_table(log.lane(k)) for k in chosen]
    table = {k: np.concatenate([t[k] for t in tables]) for k in tables[0]}
    kind = classify(table)
    out = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        m = (table["n"] > lo) & (table["n"] <= hi)
        if m.sum() < 200:
            continue
        row = dict(lane_queries=[lo, hi], trials=int(m.sum()), rejected=float(np.mean(~table["accepted"][m])))
        for i, name in enumerate(CLASSES):
            c = m & (kind == i)
            row[name] = dict(share=float(c.sum() / m.sum()),
                             rejected=float(np.mean(~table["accepted"][c])) if c.any() else None)
        rejected = m & ~table["accepted"]
        crossing = rejected & (kind == 1)
        row["rejections_by_class"] = {name: float((rejected & (kind == i)).sum() / max(1, rejected.sum()))
                                      for i, name in enumerate(CLASSES)}
        if crossing.any():
            ds, dp = table["d_sens"][crossing], table["d_pen"][crossing]
            gained = ds < 0
            row["crossing_rejections"] = dict(
                sensitivity_improved=float(np.mean(gained)),
                d_sens_q50=float(np.median(ds)), d_pen_q50=float(np.median(dp)),
                pen_over_gain_q50=float(np.median(dp[gained] / -ds[gained])) if gained.any() else None)
        inside = rejected & (kind == 0)
        if inside.any():
            row["inside_rejections_d_sens_q50"] = float(np.median(table["d_sens"][inside]))
        row["incumbent_infeasible_pen_q50"] = (float(np.median(table["inc_pen"][m & ~table["inc_feasible"]]))
                                               if (m & ~table["inc_feasible"]).any() else None)
        out.append(row)
    return dict(run=f"{log.run.parent.name}/{log.run.name}", lanes=len(chosen), bins=out)


def summarise(rows):
    merged = {}
    for r in rows:
        for b in r["bins"]:
            merged.setdefault(tuple(b["lane_queries"]), []).append(b)
    out = []
    for key, bins in merged.items():
        def mean(path):
            values = []
            for b in bins:
                v = b
                for p in path:
                    v = v.get(p) if isinstance(v, dict) else None
                if v is not None:
                    values.append(v)
            return float(np.mean(values)) if values else None
        out.append(dict(lane_queries=list(key), runs=len(bins), rejected=mean(["rejected"]),
                        share={c: mean([c, "share"]) for c in CLASSES},
                        rejected_by={c: mean([c, "rejected"]) for c in CLASSES},
                        rejections_from={c: mean(["rejections_by_class", c]) for c in CLASSES},
                        crossing_rejections_with_better_sensitivity=mean(["crossing_rejections", "sensitivity_improved"]),
                        crossing_pen_over_gain_q50=mean(["crossing_rejections", "pen_over_gain_q50"])))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--lanes", choices=("finalists", "all"), default="finalists")
    p.add_argument("batches", nargs="+", type=Path)
    a = p.parse_args(argv)
    out = {}
    for batch in a.batches:
        rows = [analyse(run, a.cache, a.lanes) for run in sorted(batch.iterdir()) if (run / "result.json").exists()]
        out[batch.name] = dict(summary=summarise(rows), runs=rows)
        for s in out[batch.name]["summary"]:
            f = lambda v: "  nan" if v is None else f"{v:5.2f}"
            print(batch.name, f"{s['lane_queries'][0]:>7}", "rej", f(s["rejected"]),
                  "share", " ".join(f(s["share"][c]) for c in CLASSES),
                  "rej|class", " ".join(f(s["rejected_by"][c]) for c in CLASSES),
                  "rej from", " ".join(f(s["rejections_from"][c]) for c in CLASSES),
                  "cross better-sens", f(s["crossing_rejections_with_better_sensitivity"]),
                  "pen/gain", f(s["crossing_pen_over_gain_q50"]), flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
