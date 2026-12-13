"""Branching finalists (``--allocation branch``): K3 of the Dec 12 transferable-global-search note.

Not in the VALLEY paper. The cut and the slot recycling are exactly ``--allocation recycle``. On top of it, once
every finalist has made ``--branch-every`` queries since the last round (or since it entered its slot), the
finalists are ranked by best feasible loss and the worst ``--branch-kill`` leave their slots; each freed slot goes
to a copy of one of the best finalists, one copy per parent per round, in rank order. A copy is a fresh lane
(new curvature, radius and random stream) at its parent's best feasible design, displaced by Gaussian
``--branch-jitter`` in chart coordinates; the parent continues unchanged. A family (all lanes descended from one
finalist) may hold at most ``--branch-cap`` slots, so at least slots / cap families survive. Finalists whose radius
collapsed are retired first. This is the selection step of go-with-the-winners and of population control in
diffusion Monte Carlo, with ranks in place of weights. ``--branch-kill 0`` is ``--allocation recycle``.
"""
from __future__ import annotations

import math

import numpy as np

from lab.valley.lanes import COLLAPSE_QUERIES, RecyclingAllocation

BRANCH = dict(branch_every=2000, branch_kill=8, branch_jitter=1e-5, branch_cap=3)  # cap 3 of 24 slots keeps >= 8 families (K3 spec: 8 parents)


def family(lane):
    return getattr(lane, "family", lane.number)


def endpoint(lane):
    """Bounded design a copy starts from: the parent's best feasible sample."""
    return None if lane.best is None else np.asarray(lane.best.x, dtype=np.float64)


class BranchingAllocation(RecyclingAllocation):
    def __init__(self, lanes, rung, slots, window, tolerance, every, kill, cap, spawn):
        super().__init__(lanes, rung, slots, window, tolerance)
        self.every, self.kill, self.cap, self.spawn = every, kill, cap, spawn
        self.since = {}  # lane number -> its query count when it entered a slot or the last round ended
        self.copies = 0

    def _enter(self, lane):
        self.since.setdefault(lane.number, lane.queries)

    def advance(self, now):
        events = super().advance(now)
        if not self.cut_done:
            return events
        for lane in self.active:  # finalists at the cut, recycled substitutes and copies
            self._enter(lane)
        if self.kill and self.active and all(lane.queries - self.since[lane.number] >= self.every
                                             for lane in self.active):
            events.append(self._round(now))
        return events

    def _round(self, now):
        ranked = sorted(self.active, key=self.rank)
        n = len(ranked)
        kill = min(self.kill, n - 1)
        top = ranked[:n - kill]  # parents come only from the lanes that would survive by rank
        collapsed = [lane for lane in ranked if lane.streak >= COLLAPSE_QUERIES]
        order = collapsed + [lane for lane in reversed(ranked) if lane not in collapsed]
        counts = {}
        for lane in ranked:
            counts[family(lane)] = counts.get(family(lane), 0) + 1
        # Victims and parents are paired one at a time, so a slot is freed only when its copy is made and the
        # cap holds after every swap (review F1, Dec 14: freeing victims up front let a family exceed it).
        parents, retire = [], []
        for lane in top:
            if len(parents) == kill:
                break
            x = endpoint(lane)
            if x is None or not np.isfinite(x).all() or not math.isfinite(lane.best_loss):
                continue
            victim = order[len(retire)]
            if counts[family(lane)] - (family(victim) == family(lane)) >= self.cap:
                continue
            counts[family(victim)] -= 1
            counts[family(lane)] = counts.get(family(lane), 0) + 1
            parents.append((lane, x))
            retire.append(victim)
        for lane in retire:
            lane.state = "retired"
        kept = [lane for lane in self.active if lane not in retire]
        made = []
        for parent, x in parents:
            child = self.spawn(parent, x, self.copies)
            self.copies += 1
            child.family = family(parent)
            self.since[child.number] = child.queries
            made.append(child)
        self.active = kept + made
        for lane in kept:
            self.since[lane.number] = lane.queries
        return dict(phase="branch", t=now, retired=[lane.number for lane in retire],
                    parents=[parent.number for parent, _ in parents], copies=[lane.number for lane in made],
                    families=len({family(lane) for lane in self.active}),
                    best=[None if not math.isfinite(lane.best_loss) else float(lane.best_loss) for lane in ranked[:3]])


def branch_problem(a):
    """Fill the branch defaults in place; return an error message or None (recycle settings are checked there)."""
    keys = tuple(BRANCH)
    if a.allocation != "branch":
        given = [k for k in keys if getattr(a, k) is not None]
        return f"--{given[0].replace('_', '-')} applies only to --allocation branch" if given else None
    for key in keys:
        if getattr(a, key) is None:
            setattr(a, key, BRANCH[key])
    if not (a.branch_every >= 8 and 0 <= a.branch_kill < a.slots and a.branch_cap >= 2
            and a.branch_jitter >= 0 and np.isfinite(a.branch_jitter)):
        return ("--allocation branch needs --branch-every >= 8, 0 <= --branch-kill < --slots, --branch-cap >= 2 "
                "and a finite nonnegative --branch-jitter")
    return None
