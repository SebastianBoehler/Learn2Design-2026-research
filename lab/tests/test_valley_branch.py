"""--allocation branch: recycle plus periodic copies of the best finalists (lab/valley/branch.py)."""
from types import SimpleNamespace

import numpy as np
import pytest

from lab.valley.branch import BRANCH, BranchingAllocation, branch_problem, family
from lab.valley.lanes import COLLAPSE_QUERIES
from lab.valley.runner import main, parser, recycle_problem

BASE = ["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "10"]


def _lane(number, best):
    return SimpleNamespace(number=number, queries=0, state="active", best_loss=best, streak=0,
                           best=None if not np.isfinite(best) else SimpleNamespace(x=np.full(3, float(number))))


class Spawner:
    def __init__(self, lanes):
        self.lanes, self.calls = lanes, []

    def __call__(self, parent, x, copy):
        self.calls.append((parent.number, x.copy(), copy))
        lane = _lane(len(self.lanes), parent.best_loss + 1.)  # a fresh lane has not reached its parent yet
        lane.best = None
        lane.source = [parent.number, copy]
        self.lanes.append(lane)
        return lane


def _cut(values, slots, every, kill, cap):
    lanes = [_lane(i, v) for i, v in enumerate(values)]
    spawn = Spawner(lanes)
    alloc = BranchingAllocation(lanes, rung=10, slots=slots, window=10 ** 6, tolerance=0., every=every,
                                kill=kill, cap=cap, spawn=spawn)
    for lane in lanes:
        lane.queries = 10
    assert [e["phase"] for e in alloc.advance(0.)] == ["halving", "finalists"]
    return lanes, spawn, alloc


def _run(alloc, queries):
    for lane in alloc.active:
        lane.queries += queries
    return alloc.advance(1.)


def test_no_round_until_every_finalist_made_the_round_length():
    lanes, spawn, alloc = _cut([-.9, -.8, -.7, -.6, .5, .6], slots=4, every=20, kill=2, cap=4)
    assert _run(alloc, 10) == []
    events = _run(alloc, 10)
    assert [e["phase"] for e in events] == ["branch"]
    # worst two finalists (lanes 3, 2) leave; the best two (0, 1) each get one copy at their best design
    assert events[0]["retired"] == [3, 2] and events[0]["parents"] == [0, 1]
    assert lanes[2].state == lanes[3].state == "retired" and lanes[0].state == lanes[1].state == "active"
    assert [c[0] for c in spawn.calls] == [0, 1] and [c[2] for c in spawn.calls] == [0, 1]
    assert np.array_equal(spawn.calls[0][1], np.zeros(3))
    assert [l.number for l in alloc.active] == [0, 1, 6, 7]
    assert lanes[6].family == 0 and lanes[7].family == 1
    # copies enter at 0 queries: the next round waits for them as well
    for lane in alloc.active[:2]:
        lane.queries += 20
    assert alloc.advance(2.) == []


def test_family_cap_skips_a_parent_whose_family_is_full():
    lanes, spawn, alloc = _cut([-.9, -.8, -.7, -.6, .5, .6], slots=4, every=20, kill=2, cap=2)
    _run(alloc, 20)  # round 1: lanes 0 and 1 copied into the slots of 3 and 2
    alloc.active[2].best_loss = alloc.active[3].best_loss = 5.  # the copies are now the worst
    lanes[1].best_loss = -.95
    events = _run(alloc, 20)
    # families 0 and 1 each hold one slot after their copies leave, so both may branch again
    assert events[0]["retired"] == [7, 6] and events[0]["parents"] == [1, 0]  # worst first, ties by number


def test_cap_holds_after_every_round_in_random_runs():
    # review F1 (Dec 14): with fewer eligible parents than slots to free, the old code let a family exceed the cap
    rng = np.random.default_rng(0)
    for trial in range(300):
        cap = int(rng.integers(2, 4))
        lanes, spawn, alloc = _cut(list(rng.normal(size=16)), slots=12, every=10, kill=int(rng.integers(1, 8)), cap=cap)
        for _ in range(8):
            for lane in alloc.active:
                lane.queries += 10
                lane.best_loss = lane.best_loss - abs(rng.normal()) * .1
                if rng.random() < .3:  # some lanes cannot be parents this round
                    lane.best = None
                elif lane.best is None:
                    lane.best = SimpleNamespace(x=np.zeros(3))
                lane.streak = COLLAPSE_QUERIES if rng.random() < .05 else 0
            events = alloc.advance(1.)
            sizes = {}
            for lane in alloc.active:
                sizes[family(lane)] = sizes.get(family(lane), 0) + 1
            assert max(sizes.values()) <= cap, (trial, sizes)
            for e in (e for e in events if e["phase"] == "branch"):
                assert len(e["retired"]) == len(e["parents"]) == len(e["copies"])
            assert len(alloc.active) == 12


def test_collapsed_finalists_leave_first_and_still_seed_a_copy():
    # empty reserve: with paused lanes left, recycle swaps a collapsed finalist out before any round
    lanes, spawn, alloc = _cut([-.9, -.8, -.7, -.6], slots=4, every=20, kill=1, cap=4)
    lanes[0].streak = COLLAPSE_QUERIES
    events = _run(alloc, 20)
    assert events[0]["retired"] == [0] and events[0]["parents"] == [0] and lanes[0].state == "retired"


def test_infeasible_lanes_are_not_parents():
    lanes, spawn, alloc = _cut([-.9, np.inf, np.inf, np.inf, np.inf], slots=4, every=20, kill=3, cap=4)
    events = _run(alloc, 20)
    assert events[0]["parents"] == [0] and events[0]["retired"] == [3]


def test_kill_zero_is_recycle():
    lanes, spawn, alloc = _cut([-.9, -.8, -.7, -.6, .5, .6], slots=4, every=20, kill=0, cap=4)
    assert all(_run(alloc, 20) == [] for _ in range(5)) and spawn.calls == []


def test_branch_arguments_are_filled_and_checked():
    a = parser().parse_args(BASE + ["--out", "/tmp/x", "--allocation", "branch", "--rungs", "2000", "--lanes", "384"])
    assert recycle_problem(a) is None and branch_problem(a) is None
    assert (a.branch_every, a.branch_kill, a.branch_jitter, a.branch_cap) == tuple(BRANCH.values())
    a = parser().parse_args(BASE + ["--out", "/tmp/x", "--allocation", "recycle", "--rungs", "2000", "--branch-kill", "2"])
    assert "applies only to --allocation branch" in branch_problem(a)


@pytest.mark.parametrize("extra", [
    ["--allocation", "branch"],  # the default rungs have four values
    ["--allocation", "branch", "--rungs", "100", "--slots", "24", "--branch-kill", "24"],
    ["--allocation", "branch", "--rungs", "100", "--slots", "24", "--branch-every", "4"],
    ["--allocation", "branch", "--rungs", "100", "--slots", "24", "--branch-cap", "1"],
    ["--allocation", "branch", "--rungs", "100", "--slots", "24", "--branch-jitter", "-1"],
])
def test_invalid_branch_arguments_are_rejected_before_any_run(tmp_path, extra):
    with pytest.raises(SystemExit):
        main(BASE + ["--out", str(tmp_path / "run")] + extra)
    assert not (tmp_path / "run").exists()
