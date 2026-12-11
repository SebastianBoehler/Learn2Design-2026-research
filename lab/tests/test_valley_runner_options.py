"""Runner options beyond the paper: chart-uniform starts, recycled finalist slots, wide lane counts."""
from types import SimpleNamespace

import numpy as np
import pytest

from lab.tests.test_valley_chart import chart_fixture
from lab.valley.chart import chart_uniform
from lab.valley.lanes import COLLAPSE_QUERIES, RecyclingAllocation
from lab.valley.runner import MAX_LANES, RECYCLE, main, parser, recycle_problem


def test_chart_uniform_starts_are_reproducible_and_land_in_the_box():
    chart = chart_fixture()
    y = chart_uniform(chart, 4000, 7)
    assert np.array_equal(y, chart_uniform(chart, 4000, 7)) and not np.array_equal(y, chart_uniform(chart, 4000, 8))
    x = np.asarray(chart.batch_forward(y))
    assert (x >= chart.low).all() and (x <= chart.high).all()
    # arcsine law: a scalar sits in the outer 5 % at either end with probability 2 (2/pi) asin(sqrt(.05))
    u = (x[:, 8] - chart.low[8]) / chart.width[8]
    expected = 4 / np.pi * np.arcsin(np.sqrt(.05))  # 0.287; a box-uniform draw gives 0.10
    assert abs(np.mean((u < .05) | (u > .95)) - expected) < .03
    # mirror pair: uniform radius on [0, S], uniform angle
    for i, j, _ in (chart.optics, chart.squeezers):
        radius, angle = np.hypot(y[:, i], y[:, j]), np.arctan2(y[:, j], y[:, i])
        assert radius.max() <= 10 and abs(np.mean(radius) - 5) < .2
        assert angle.min() < -3 and angle.max() > 3 and abs(np.mean(angle)) < .1
    pullback = np.asarray(chart.batch_pullback(y[:256], np.ones((256, chart.low.size))))
    assert np.isfinite(pullback).all()


def _lane(number, best):
    return SimpleNamespace(number=number, queries=0, state="active", best_loss=best, streak=0)


def test_recycling_cuts_once_and_refills_settled_or_collapsed_slots_from_the_ranked_reserve():
    lanes = [_lane(i, v) for i, v in enumerate([.5, -.9, .1, -.8, -.2, .9])]
    alloc = RecyclingAllocation(lanes, rung=100, slots=2, window=80, tolerance=1e-3)
    assert alloc.advance(0.) == []  # no cut before every lane reached the rung
    for lane in lanes:
        lane.queries = 100
    assert [e["phase"] for e in alloc.advance(1.)] == ["halving", "finalists"]
    assert [l.number for l in alloc.active] == [1, 3] and [l.number for l in alloc.reserve] == [4, 2, 0, 5]
    assert {l.state for l in alloc.reserve} == {"paused"}
    swaps = []
    for _ in range(12):  # lane 1 keeps improving, lane 3 is flat
        for lane in alloc.active:
            lane.queries += 10
        lanes[1].best_loss -= .01
        swaps += alloc.advance(2.)
    # the window is observed from the first check after the cut (110 queries), so lane 3 settles at 190
    assert swaps[0] == dict(phase="replacement", t=2., lane=3, substitute=4, reason="settled", lane_queries=190)
    assert lanes[3].state == "retired" and lanes[4].state == "active" and lanes[1].state == "active"
    lanes[1].streak = COLLAPSE_QUERIES
    assert any(e["lane"] == 1 and e["reason"] == "collapsed" for e in alloc.advance(3.))
    assert lanes[1].state == "retired"


def test_recycling_keeps_lanes_running_when_the_reserve_is_empty():
    lanes = [_lane(0, -.5), _lane(1, -.4)]
    alloc = RecyclingAllocation(lanes, rung=10, slots=2, window=20, tolerance=1e-3)
    for lane in lanes:
        lane.queries = 10
    alloc.advance(0.)
    for _ in range(10):
        for lane in lanes:
            lane.queries += 10
        assert alloc.advance(0.) == []
    assert len(alloc.active) == 2


def test_recycling_frees_a_slot_held_without_a_feasible_point_for_a_full_window():
    lanes = [_lane(0, np.inf), _lane(1, np.inf), _lane(2, np.inf)]
    alloc = RecyclingAllocation(lanes, rung=10, slots=1, window=20, tolerance=1e-3)
    for lane in lanes:
        lane.queries = 10
    alloc.advance(0.)
    events = []
    for _ in range(4):
        alloc.active[0].queries += 10
        events += alloc.advance(0.)
    assert events and events[0]["lane"] == 0 and events[0]["reason"] == "settled" and lanes[0].state == "retired"


def test_recycling_keeps_a_lane_that_turns_feasible_and_keeps_gaining():
    lanes = [_lane(0, np.inf), _lane(1, np.inf)]
    alloc = RecyclingAllocation(lanes, rung=10, slots=1, window=40, tolerance=1e-3)
    for lane in lanes:
        lane.queries = 10
    alloc.advance(0.)
    lane = alloc.active[0]
    for step in range(12):
        lane.queries += 10
        if step >= 1:
            lane.best_loss = .5 - .01 * step  # feasible from the second check on, still gaining
        assert alloc.advance(0.) == []
    assert lane.state == "active"


BASE = ["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "10"]


@pytest.mark.parametrize("extra", [
    ["--allocation", "recycle"],  # the default rungs have four values
    ["--allocation", "recycle", "--rungs", "100", "--slots", "48"],
    ["--allocation", "recycle", "--rungs", "100", "--finalist-queries", "10"],
    ["--allocation", "recycle", "--rungs", "100", "--settle-window", "4"],
    ["--lanes", str(MAX_LANES + 1)],
])
def test_runner_rejects_inconsistent_options_before_any_work(tmp_path, extra):
    with pytest.raises(SystemExit):
        main(BASE + ["--out", str(tmp_path / "run")] + extra)
    assert not (tmp_path / "run").exists()


def test_valid_recycle_arguments_are_accepted_and_filled():
    a = parser().parse_args(BASE + ["--out", "/tmp/x", "--allocation", "recycle", "--rungs", "2000", "--lanes", "384"])
    assert recycle_problem(a) is None and (a.slots, a.settle_window, a.settle_tolerance) == tuple(RECYCLE.values())
    a = parser().parse_args(BASE + ["--out", "/tmp/x", "--allocation", "recycle", "--rungs", "2000:4000"])
    assert recycle_problem(a)  # more than one rung


def test_recycle_flags_are_refused_under_halving():
    a = parser().parse_args(BASE + ["--out", "/tmp/x", "--slots", "24"])
    assert "applies only to --allocation recycle" in recycle_problem(a)
    assert recycle_problem(parser().parse_args(BASE + ["--out", "/tmp/x"])) is None


def test_lane_bound_allows_wide_arms():
    assert MAX_LANES >= 1344
