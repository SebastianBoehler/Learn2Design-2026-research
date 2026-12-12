"""Probe and refine: cheap coarse-grid descents find basins, fresh full-grid lanes refine the best of them.

Not in the paper (``--allocation probe``; Dec 12, owner's level-of-detail idea, cf. poster Figure 5).
Phase 1 runs every start on the 10-frequency grid under its own halving rungs up to ``probe_queries`` per lane
or until ``probe_seconds`` on the scored clock, whichever comes first. The grid cuts the evaluator part of a
row to about 0.2, but on an H100 the per-lane SR1 algebra (about 4.5 ms, independent of the grid) dominates,
so a coarse row costs about 0.7 of a full one there (review F1, Dec 12). Phase 2 ranks the probed lanes by their best coarse feasible loss, keeps at
most ``basins`` endpoints that lie at least ``separation`` apart (RMS distance in the unit parameter box) and
starts ``per_basin`` fresh full-grid lanes at each, the first exactly at the endpoint and the rest jittered in
chart coordinates. Fresh lanes reset the SR1 curvature, so coarse secant pairs never enter the full model
(preprint critique, "Coarse-grid bias"). Phase 3 is the paper's halving (or no rungs) on the refine lanes,
with finalists to the clock. Coarse rows are charged on the same wall clock but are never scored."""
from __future__ import annotations

import math

import numpy as np

from lab.valley.lanes import Allocation

PROBE = dict(probe_queries=2000, probe_rungs=(500, 1000), probe_seconds=None, basins=24, per_basin=1,
             basin_jitter=0.0, basin_separation=0.01)


def coarse_rank(lane):
    """Best coarse feasible loss first; lanes that never were feasible follow by their current loss."""
    current = lane.current.loss if lane.current is not None and math.isfinite(lane.current.loss) else math.inf
    return (lane.best_loss, current, lane.number)


def unit(x, bounds):
    lo, hi = (np.asarray(b, dtype=np.float64) for b in bounds)
    return (np.asarray(x, dtype=np.float64) - lo) / (hi - lo)


def endpoint(lane):
    """Bounded design a refine lane starts from: the lane's best feasible sample, else its current one."""
    sample = lane.best if lane.best is not None else lane.current
    return None if sample is None else np.asarray(sample.x, dtype=np.float64)


def select_basins(lanes, count, separation, bounds):
    """Greedy distinct endpoints in coarse rank order; returns [(lane, bounded x)] and the pairwise minimum."""
    chosen = []
    for lane in sorted(lanes, key=coarse_rank):
        if len(chosen) == count:
            break
        if getattr(lane, "state", "") == "invalid_start":
            continue
        x = endpoint(lane)
        if x is None or not np.isfinite(x).all():
            continue
        u = unit(x, bounds)
        if all(np.sqrt(np.mean((u - unit(other, bounds)) ** 2)) >= separation for _, other in chosen):
            chosen.append((lane, x))
    gaps = [np.sqrt(np.mean((unit(a, bounds) - unit(b, bounds)) ** 2))
            for i, (_, a) in enumerate(chosen) for _, b in chosen[i + 1:]]
    return chosen, (min(gaps) if gaps else None)


class CoarseAllocation(Allocation):
    """The paper's halving on probe lanes; lanes without a feasible point rank by their current loss."""
    rank = staticmethod(coarse_rank)


class ProbeAllocation:
    """Coarse probe allocation, then a full-grid allocation over lanes made by ``spawn``.

    ``spawn(list of (source lane, bounded x, copy index))`` returns new full-grid lanes; ``refine(lanes)``
    returns their allocation. ``active`` is empty only when both phases are done (finalists hit a cap)."""

    def __init__(self, lanes, probe_queries, probe_rungs, basins, separation, per_basin, bounds, spawn, refine,
                 deadline=math.inf):
        self.probe_lanes = list(lanes)
        self.inner = CoarseAllocation(self.probe_lanes, probe_rungs, probe_queries, "total")
        self.basins, self.separation, self.per_basin = basins, separation, per_basin
        self.bounds, self.spawn, self.refine = bounds, spawn, refine
        self.phase = "probe"
        self.deadline = deadline  # scored-clock seconds after which the probe stage ends regardless
        self.refine_lanes = []

    @property
    def active(self):
        return self.inner.active

    def advance(self, now):
        events = [dict(e, stage=self.phase) for e in self.inner.advance(now)]
        late = self.phase == "probe" and now >= self.deadline
        if self.phase == "probe" and (late or not self.inner.active):
            for lane in self.inner.active:
                lane.state = "probe_clock"  # stopped by the clock limit, still ranked
            chosen, gap = select_basins(self.probe_lanes, self.basins, self.separation, self.bounds)
            sources = [(lane, x, k) for lane, x in chosen for k in range(self.per_basin)]
            self.refine_lanes = self.spawn(sources)
            self.inner = self.refine(self.refine_lanes)
            self.phase = "refine"
            events.append(dict(phase="basins", t=now, reason="clock" if late else "queries",
                               probed=len(self.probe_lanes),
                               probe_queries=sum(lane.queries for lane in self.probe_lanes),
                               basins=[dict(lane=lane.number, coarse_best=lane.best_loss if math.isfinite(
                                   lane.best_loss) else None) for lane, _ in chosen],
                               min_separation=gap, refine_lanes=[lane.number for lane in self.refine_lanes]))
        return events


def probe_problem(a, max_lanes):
    """Fill the probe defaults in place; return an error message or None."""
    keys = tuple(PROBE)
    if a.allocation != "probe":
        given = [k for k in keys if getattr(a, k) is not None]
        return f"--{given[0].replace('_', '-')} applies only to --allocation probe" if given else None
    for key in keys:
        if getattr(a, key) is None:
            setattr(a, key, PROBE[key])
    if a.probe_seconds is None:
        a.probe_seconds = a.budget / 4  # 3,600 s of a 4 h run
    rungs_ok = all(r < a.probe_queries for r in a.probe_rungs)
    if not (a.nfreq == 50 and a.probe_queries >= 2 and rungs_ok and 0 < a.probe_seconds < a.budget and 1 <= a.basins <= a.lanes
            and 1 <= a.per_basin and a.basins * a.per_basin <= max_lanes
            and a.basin_jitter >= 0 and np.isfinite(a.basin_jitter) and (a.per_basin == 1 or a.basin_jitter > 0)
            and a.basin_separation >= 0 and np.isfinite(a.basin_separation)):
        return ("--allocation probe needs --nfreq 50 (the refine grid), probe rungs below --probe-queries >= 2, "
                "0 < --probe-seconds < --budget, "
                f"1 <= --basins <= --lanes, --basins x --per-basin <= {max_lanes}, a finite nonnegative "
                "--basin-separation, and --basin-jitter > 0 when --per-basin > 1")
    return None
