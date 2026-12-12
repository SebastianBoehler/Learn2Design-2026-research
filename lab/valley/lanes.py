"""Per-lane optimizer state and the independent successive-halving schedule."""
from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from lab.valley.step import ACCEPTANCE, RADIUS_INITIAL, Proposal

ROUGHNESS_OFFSET = 1e-12
COLLAPSE_RADIUS = 1e-12
COLLAPSE_QUERIES = 256


@dataclass
class Query:
    kind: str
    y: np.ndarray
    proposal: Proposal | None = None


@dataclass
class Sample:
    x: np.ndarray
    loss: float
    gradient: np.ndarray
    sensitivity: float
    penalty: float
    feasible: bool


@dataclass
class Roughness:
    offset: np.ndarray
    first: float | None = None


class Lane:
    def __init__(self, number, y, step, rng, scatter):
        self.number, self.y, self.step, self.rng = number, y, step, rng
        self.scatter = scatter
        self.current = self.best = None
        self.radius = RADIUS_INITIAL
        self.streak = self.queries = self.trials = self.probes = self.rejections = 0
        self.best_query = None
        self.pending = self.restore_radius = None
        self.state = "active"
        self.fidelity = "full"  # "coarse" only for --allocation probe lanes on the 10-frequency grid

    def propose(self):
        if self.current is None:
            return Query("start", self.y)
        if self.pending is not None:
            sign = 1 if self.pending.first is None else -1
            return Query("roughness", self.y + sign * self.pending.offset)
        proposal = self.step.propose(self.current.gradient, self.radius)
        return Query("trial", self.y + proposal.step, proposal)

    def consume(self, query, sample, index):
        self.queries += 1
        if sample.feasible and np.isfinite(sample.sensitivity) and sample.sensitivity < self.best_loss:
            self.best, self.best_query = sample, index
        if query.kind == "start":
            self.current = sample
            if not (np.isfinite(sample.loss) and np.isfinite(sample.gradient).all()):
                self.state = "invalid_start"
            return None, None
        if query.kind == "roughness":
            self.probes += 1
            self.step.forget()
            if self.pending.first is None:
                self.pending.first = sample.sensitivity
            else:
                mean = .5 * (self.pending.first + sample.sensitivity)
                if math.isfinite(mean):
                    # Only the comparison loss changes. Keep the actual sampled
                    # design, gradient, physical feasibility and endpoint score.
                    self.reference_loss = self.current.penalty + mean
                self.pending = None
            self._track_radius()
            return None, None

        self.trials += 1
        proposal = query.proposal
        current = self.current
        displacement = query.y - self.y
        self.step.observe(current.gradient, sample.gradient, displacement)
        current_loss = getattr(self, "reference_loss", current.loss)
        valid = np.isfinite(sample.loss) and np.isfinite(sample.gradient).all()
        if getattr(self.step, "accept_all", False):
            # Plain Adam: every finite trial moves, no radius and no probes.
            self.rejections += not valid
            if valid:
                self.y, self.current, self.reference_loss = query.y, sample, sample.loss
            return bool(valid), None
        rho = (current_loss - sample.loss) / proposal.prediction if valid and proposal.prediction > 0 else -math.inf
        accepted = bool(rho > ACCEPTANCE)
        radius = self.radius
        self.radius = proposal.radius_after(rho, radius, np.linalg.norm(displacement))
        if rho >= .25 and self.restore_radius is not None:
            self.radius = max(self.radius, self.restore_radius)
            self.restore_radius = None
        if accepted:
            self.y, self.current = query.y, sample
            self.reference_loss = sample.loss
        else:
            self.rejections += 1
            if self.scatter and proposal.prediction < 3 * self.scatter:
                u = self.rng.normal(size=len(self.y))
                self.pending = Roughness(ROUGHNESS_OFFSET * u / np.linalg.norm(u))
                self.restore_radius = max(radius, self.restore_radius or 0.)
        self._track_radius()
        return accepted, rho

    def _track_radius(self):
        self.streak = self.streak + 1 if self.radius < COLLAPSE_RADIUS else 0

    @property
    def best_loss(self):
        return self.best.sensitivity if self.best is not None else math.inf


class Allocation:
    def __init__(self, lanes, rungs, finalist_limit, finalist_mode):
        self.active = list(lanes)
        self.rungs = iter(rungs)
        self.rung = next(self.rungs, None)
        self.last_cut = []
        self.ever_final = False
        self.finalist_limit = finalist_limit
        self.finalist_mode = finalist_mode
        self.final_from = rungs[-1] if rungs else 0

    @staticmethod
    def rank(lane):
        return lane.best_loss, lane.number

    def advance(self, now):
        events = []
        self.active = [lane for lane in self.active if lane.state == "active"]
        if self.active and self.rung is not None and min(lane.queries for lane in self.active) >= self.rung:
            ranked = sorted(self.active, key=self.rank)
            count = max(4, (len(ranked) + 1) // 2)
            kept, cut = ranked[:count], ranked[count:]
            for lane in cut:
                lane.state = "paused"
            self.active = kept
            events.append(dict(phase="halving", t=now, queries_per_lane=self.rung,
                               kept=[lane.number for lane in kept], cut=[lane.number for lane in cut]))
            self.rung = next(self.rungs, None)
            if self.rung is None:
                self.last_cut = cut
        if self.rung is None and self.active:
            if not self.ever_final:
                self.ever_final = True
                events.append(dict(phase="finalists", t=now, lanes=[lane.number for lane in self.active]))
            next_active = []
            for lane in self.active:
                limit = self.finalist_limit + (self.final_from if self.finalist_mode == "additional" else 0)
                if self.finalist_limit and lane.queries >= limit:
                    lane.state = "query_limit"
                elif lane.streak >= COLLAPSE_QUERIES and self.last_cut:
                    substitute = self.last_cut.pop(0)
                    lane.state, substitute.state = "replaced", "active"
                    next_active.append(substitute)
                    events.append(dict(phase="replacement", t=now, lane=lane.number, substitute=substitute.number))
                else:
                    next_active.append(lane)
            self.active = next_active
        return events


class RecyclingAllocation:
    """One cut at ``rung`` queries per lane, ``slots`` finalists, and slots recycled down the ranked reserve.

    Not in the paper (``--allocation recycle``; from the Dec 12 theory note, lab/valley_next/fable). A finalist
    leaves its slot once its best feasible loss gained less than ``tolerance`` over its last ``window``
    queries, or once its radius stayed below 1e-12 for 256 queries. The best paused lane takes the slot and
    continues from its own state. With an empty reserve a lane keeps running, so batches never idle."""

    def __init__(self, lanes, rung, slots, window, tolerance):
        self.active = list(lanes)
        self.rung, self.slots, self.window, self.tolerance = rung, slots, window, tolerance
        self.reserve = []
        self.cut_done = False
        self.marks = {}  # lane number -> (queries, best) checkpoints, at most one per window/8 queries

    rank = staticmethod(Allocation.rank)

    def _settled(self, lane):
        marks = self.marks.setdefault(lane.number, [(lane.queries, lane.best_loss)])
        if lane.queries - marks[-1][0] >= self.window / 8:
            marks.append((lane.queries, lane.best_loss))
        while len(marks) > 1 and lane.queries - marks[1][0] >= self.window:
            marks.pop(0)
        old_queries, old_best = marks[0]
        if lane.queries - old_queries < self.window:
            return False
        if not math.isfinite(lane.best_loss):
            return True  # a full window in the slot without a feasible point (review F1, Dec 12)
        return math.isfinite(old_best) and old_best - lane.best_loss < self.tolerance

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
