import numpy as np

from lab.valley.lanes import COLLAPSE_QUERIES, Allocation, Lane, Sample
from lab.valley.step import ValleyStep


def test_literal_halving_and_last_cut_replacement():
    lanes = [Lane(i, np.ones(2), ValleyStep(2), np.random.default_rng(i), 0.) for i in range(48)]
    for lane in lanes:
        lane.best = Sample(np.ones(2), lane.number, np.ones(2), lane.number, 0., True)
    allocation = Allocation(lanes, (500, 1000, 2000, 4000), 20000, "total")
    for rung, count in zip((500, 1000, 2000, 4000), (24, 12, 6, 4), strict=True):
        for lane in allocation.active:
            lane.queries = rung
        events = allocation.advance(rung / 2)
        assert events[0]["queries_per_lane"] == rung
        assert len(allocation.active) == count
    lanes[0].streak = COLLAPSE_QUERIES
    events = allocation.advance(2001)
    assert events[0]["substitute"] == 4
    assert {lane.number for lane in allocation.active} == {1, 2, 3, 4}
    assert lanes[4].queries == 4000


def test_roughness_uses_two_queries_and_keeps_real_best_endpoint():
    lane = Lane(0, np.zeros(2), ValleyStep(2), np.random.default_rng(1), 3e-8)
    current = Sample(np.zeros(2), .1, np.array([1e-8, 0]), 0., .1, False)
    lane.consume(lane.propose(), current, 1)
    trial = Sample(np.ones(2), .11, np.array([1e-8, 0]), .01, .1, False)
    accepted, _ = lane.consume(lane.propose(), trial, 2)
    assert not accepted
    probe_a, probe_b = [Sample(np.full(2, i), i / 10, np.zeros(2), i / 100, i, True)
                        for i in (1, 3)]
    plus = lane.propose()
    lane.consume(plus, probe_a, 3)
    minus = lane.propose()
    lane.consume(minus, probe_b, 4)
    np.testing.assert_allclose(plus.y + minus.y, lane.y * 2)
    assert lane.current is current
    assert lane.best is probe_a
    assert lane.reference_loss == .12 or np.isclose(lane.reference_loss, .12)
    assert lane.queries == 4 and lane.probes == 2 and lane.trials == 1
