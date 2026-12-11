"""Stop paying for converged lanes: a retire rule, its replay on saved logs, and a drop-in allocation.

The 4-h logs show that a VALLEY-inspired lane is within 1e-3 of its final best after about 30k
queries, while a finalist of the stock schedule receives 100k-450k. `settle_point` is the retire rule
(no gain above `tolerance` within the last `window` queries). `replay` applies it to the logged
finalists of a run and reports what it would have cost in depth and freed in queries.
`RecyclingAllocation` has the interface of lab.valley.lanes.Allocation: one late cut, a fixed number of
finalist slots, and every retired or collapsed finalist replaced by the best paused lane.

  .venv/bin/python -m lab.valley_next.fable.allocation --cache CACHE --out OUT.json BATCH_DIR [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

COLLAPSE_RADIUS = 1e-12
COLLAPSE_QUERIES = 256


def settle_point(n, best, window, tolerance, min_queries=0):
    """First lane-query count at which the running best gained less than tolerance over the last window.

    n: increasing lane-query counts; best: running best feasible loss (inf before the first feasible
    point). Returns None if the rule never fires within the logged queries."""
    n, best = np.asarray(n), np.asarray(best, dtype=float)
    past = np.searchsorted(n, n - window, side="right") - 1  # row index `window` queries earlier
    ok = (past >= 0) & (n >= max(min_queries, window))
    earlier = np.where(ok, best[np.maximum(past, 0)], np.inf)
    fired = ok & np.isfinite(earlier) & (earlier - best < tolerance)
    hit = np.flatnonzero(fired)
    return int(n[hit[0]]) if len(hit) else None


def replay(log, window, tolerance, min_queries=4000):
    """Apply the retire rule to a run's logged finalists."""
    events = log.events("finalists")
    lanes = events[0]["lanes"] if events else sorted(log.bounds)
    lanes = lanes + [e["substitute"] for e in log.events("replacement")]
    rows, kept_best, full_best, freed = [], np.inf, np.inf, 0
    for k in lanes:
        n, best = log.best_curve(k)
        at = settle_point(n, best, window, tolerance, min_queries)
        stop = at if at is not None else int(n[-1])
        value = float(best[np.searchsorted(n, stop, side="right") - 1])
        rows.append(dict(lane=k, queries=int(n[-1]), retire_at=at, value_at_retire=value, final=float(best[-1])))
        kept_best, full_best = min(kept_best, value), min(full_best, float(best[-1]))
        freed += int(n[-1]) - stop
    total = int(log.result["eval_count"])
    return dict(run=f"{log.run.parent.name}/{log.run.name}", finalists=len(lanes), total_queries=total,
                freed_queries=freed, freed_share=freed / total, run_regret=kept_best - full_best,
                retire_at_q50=float(np.median([r["retire_at"] for r in rows if r["retire_at"]] or [np.nan])),
                never_fired=sum(r["retire_at"] is None for r in rows), lanes=rows)


class RecyclingAllocation:
    """One cut at `rung` queries per lane, `slots` finalists, and slots recycled down the ranked reserve.

    A finalist leaves its slot when its best feasible loss gained less than `tolerance` over its last
    `window` queries, or when its radius stayed below 1e-12 for 256 queries. The best paused lane takes
    the slot and continues from its own state. With an empty reserve the retired lane keeps running, so
    the evaluator batch never idles. Duck-typed on lab.valley.lanes.Lane: number, queries, state,
    best_loss, streak."""

    def __init__(self, lanes, rung, slots, window=8000, tolerance=1e-3):
        self.active = list(lanes)
        self.rung, self.slots, self.window, self.tolerance = rung, slots, window, tolerance
        self.reserve = []
        self.cut_done = False
        self.marks = {}  # lane number -> list of (queries, best) checkpoints, at most one per window/8

    @staticmethod
    def rank(lane):
        return lane.best_loss, lane.number

    def _settled(self, lane):
        marks = self.marks.setdefault(lane.number, [(lane.queries, lane.best_loss)])
        if lane.queries - marks[-1][0] >= self.window / 8:
            marks.append((lane.queries, lane.best_loss))
        while len(marks) > 1 and lane.queries - marks[1][0] >= self.window:
            marks.pop(0)
        old_queries, old_best = marks[0]
        return (lane.queries - old_queries >= self.window and np.isfinite(old_best)
                and old_best - lane.best_loss < self.tolerance)

    def advance(self, now):
        events = []
        self.active = [lane for lane in self.active if lane.state == "active"]
        if not self.cut_done:
            if self.active and min(lane.queries for lane in self.active) >= self.rung:
                ranked = sorted(self.active, key=self.rank)
                kept, cut = ranked[:self.slots], ranked[self.slots:]
                for lane in cut:
                    lane.state = "paused"
                self.active, self.reserve, self.cut_done = kept, cut, True
                events.append(dict(phase="halving", t=now, queries_per_lane=self.rung,
                                   kept=[lane.number for lane in kept], cut=[lane.number for lane in cut]))
                events.append(dict(phase="finalists", t=now, lanes=[lane.number for lane in kept]))
            return events
        next_active = []
        for lane in self.active:
            collapsed = lane.streak >= COLLAPSE_QUERIES
            if self.reserve and (collapsed or self._settled(lane)):
                substitute = self.reserve.pop(0)
                lane.state, substitute.state = "retired", "active"
                next_active.append(substitute)
                events.append(dict(phase="replacement", t=now, lane=lane.number, substitute=substitute.number,
                                   reason="collapsed" if collapsed else "settled", lane_queries=lane.queries))
            else:
                next_active.append(lane)
        self.active = next_active
        return events


def main(argv=None):
    from lab.valley_next.fable.cache import RunLog

    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--windows", type=int, nargs="+", default=[4000, 8000, 16000])
    p.add_argument("--tolerances", type=float, nargs="+", default=[1e-3, 3e-4])
    p.add_argument("batches", nargs="+", type=Path)
    a = p.parse_args(argv)
    out = {}
    for batch in a.batches:
        logs = [RunLog(run, a.cache) for run in sorted(batch.iterdir()) if (run / "result.json").exists()]
        out[batch.name] = []
        for window in a.windows:
            for tolerance in a.tolerances:
                rows = [replay(log, window, tolerance) for log in logs]
                summary = dict(window=window, tolerance=tolerance,
                               mean_run_regret=float(np.mean([r["run_regret"] for r in rows])),
                               max_run_regret=float(np.max([r["run_regret"] for r in rows])),
                               mean_freed_share=float(np.mean([r["freed_share"] for r in rows])),
                               retire_at_q50=float(np.nanmedian([r["retire_at_q50"] for r in rows])),
                               mean_freed_queries=float(np.mean([r["freed_queries"] for r in rows])))
                out[batch.name].append(dict(summary=summary, runs=[{k: v for k, v in r.items() if k != "lanes"} for r in rows]))
                print(batch.name, json.dumps(summary), flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
