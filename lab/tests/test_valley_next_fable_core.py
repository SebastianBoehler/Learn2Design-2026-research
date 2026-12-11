"""Unit tests for the Dec 12 VALLEY analysis and prototypes (lab/valley_next/fable), no evaluator needed."""
import json
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.optimize import minimize

from lab.valley_next.fable import allocation, boundary, cache, kkt, repeats


def _row(lane, n, phase, loss, pen, feasible, accepted, radius=.1, scored=True):
    return json.dumps(dict(lane=lane, lane_queries=n, phase=phase, scored=scored, objective_seconds=float(n),
                           loss=loss, sensitivity=None if loss is None else loss - pen, penalty=pen, feasible=feasible,
                           accepted=accepted, rho=None if accepted is None else (.5 if accepted else -1.), radius=radius))


def test_parse_sorts_by_lane_and_skips_unscored_rows():
    lines = [_row(1, 1, "start", 2., 0., True, None), _row(0, 2, "trial", 1., 0., True, True),
             _row(0, 1, "start", 3., 0., True, None), _row(0, 3, "trial", None, 0., False, False),
             _row(1, 2, "trial", 9., 0., True, False, scored=False)]
    cols = cache.parse(lines)
    assert cols["lane"].tolist() == [0, 0, 0, 1] and cols["n"].tolist() == [1, 2, 3, 1]
    assert cols["acc"].tolist() == [-1, 1, 0, -1] and np.isnan(cols["loss"][2])


def test_trial_table_splits_loss_change_against_the_last_accepted_point():
    lines = [_row(0, 1, "start", 1.0, 0., True, None),
             _row(0, 2, "trial", 0.8, 0., True, True),        # inside -> inside, accepted
             _row(0, 3, "trial", 0.9, .3, False, False),      # leaves the feasible set, rejected
             _row(0, 4, "roughness", 0.8, 0., True, None),
             _row(0, 5, "trial", 0.7, .05, False, True),      # accepted although over a limit
             _row(0, 6, "trial", 0.6, 0., True, True)]        # outside -> inside
    table = boundary.trial_table(cache.parse(lines))
    assert boundary.classify(table).tolist() == [0, 1, 1, 2]
    assert table["accepted"].tolist() == [True, False, True, True]
    # rejected crossing trial: sensitivity improved by 0.2 while the penalty rose by 0.3
    assert table["d_sens"][1] == pytest.approx(-.2) and table["d_pen"][1] == pytest.approx(.3)


def test_multipliers_recover_a_kkt_point():
    rng = np.random.default_rng(0)
    J = rng.normal(size=(3, 12))
    lam = np.array([.4, 0., 1.3])
    g = -J.T @ lam
    estimate, residual = kkt.multipliers(g, J)
    assert estimate == pytest.approx(lam, abs=1e-10) and np.linalg.norm(residual) < 1e-10


def test_constrained_step_matches_a_reference_qp_solver():
    rng = np.random.default_rng(1)
    d = 8
    A = rng.normal(size=(d, d))
    H = A + A.T  # indefinite: the step must use eigenvalue magnitudes
    g = rng.normal(size=d)
    J = rng.normal(size=(2, d))
    c = np.array([-.02, 0.])
    step, nu, mu, decrease = kkt.constrained_step(H, g, J, c, radius=1e3)
    w, V = np.linalg.eigh(H)
    B = V @ np.diag(np.abs(w)) @ V.T
    ref = minimize(lambda p: g @ p + .5 * p @ B @ p, np.zeros(d), jac=lambda p: g + B @ p, method="SLSQP",
                   constraints=[dict(type="ineq", fun=lambda p: -c - J @ p, jac=lambda p: -J)],
                   options=dict(ftol=1e-14, maxiter=500))
    assert mu == 0. and step == pytest.approx(ref.x, abs=1e-5)
    assert np.all(J @ step <= -c + 1e-9) and np.all(nu >= 0) and decrease > 0


def test_constrained_step_respects_the_radius():
    rng = np.random.default_rng(2)
    H = np.diag([1e10, 1., 1e-3, -5.])
    g = rng.normal(size=4)
    step, _, mu, decrease = kkt.constrained_step(H, g, np.zeros((0, 4)), np.zeros(0), radius=1e-2)
    assert np.linalg.norm(step) <= 1e-2 * (1 + 1e-6) and mu > 0 and decrease > 0
    assert abs(step[0]) < 1e-9  # the stiff direction takes its Newton step, not the radius


def test_kkt_report_sees_no_gain_at_a_constrained_minimum():
    # minimise x0 + x1^2 subject to -x0 <= 0: optimum at the origin with multiplier 1
    g, H, J = np.array([1., 0.]), np.diag([0., 2.]), np.array([[-1., 0.]])
    lam, _ = kkt.multipliers(g, J)
    report = kkt.kkt_report(g, H, J, lam)
    assert lam == pytest.approx([1.]) and report["kkt_residual_relative"] < 1e-12
    assert report["reduced_negative"] == 0 and report["newton_decrement_by_stiffness"][">=1e-3"] < 1e-20


def test_settle_point_fires_after_a_flat_window_only():
    n = np.arange(1, 30001)
    best = np.where(n < 10000, 1. - n / 10000., 0.)  # improves until 10k, then flat
    # fires once the point 4,000 queries back is within 1e-3 of the plateau value
    assert allocation.settle_point(n, best, window=4000, tolerance=1e-3) == 13991
    assert allocation.settle_point(n, best, window=40000, tolerance=1e-3) is None
    late = np.where(n < 20000, 0., -1.)  # a plateau that ends in a drop: a short window retires too early
    assert allocation.settle_point(n, late, window=4000, tolerance=1e-3) == 4001


def _lane(number, best):
    return SimpleNamespace(number=number, queries=0, state="active", best_loss=best, streak=0)


def test_recycling_allocation_cuts_once_and_refills_slots_from_the_ranked_reserve():
    lanes = [_lane(i, v) for i, v in enumerate([.5, -.9, .1, -.8, -.2, .9])]
    alloc = allocation.RecyclingAllocation(lanes, rung=100, slots=2, window=80, tolerance=1e-3)
    for lane in lanes:
        lane.queries = 100
    events = alloc.advance(1.)
    assert [e["phase"] for e in events] == ["halving", "finalists"]
    assert [lane.number for lane in alloc.active] == [1, 3] and [lane.number for lane in alloc.reserve] == [4, 2, 0, 5]
    swaps = []
    for _ in range(12):  # lane 1 keeps improving, lane 3 is flat
        for lane in alloc.active:
            lane.queries += 10
        lanes[1].best_loss -= .01
        swaps += alloc.advance(2.)
    assert swaps and swaps[0]["lane"] == 3 and swaps[0]["substitute"] == 4 and swaps[0]["reason"] == "settled"
    assert lanes[3].state == "retired" and lanes[1].state == "active"
    lanes[1].streak = 256  # a collapsed radius frees the slot at once
    assert any(e["lane"] == 1 and e["reason"] == "collapsed" for e in alloc.advance(3.))


def test_recycling_allocation_keeps_lanes_when_the_reserve_is_empty():
    lanes = [_lane(0, -.5), _lane(1, -.4)]
    alloc = allocation.RecyclingAllocation(lanes, rung=10, slots=2, window=20)
    for lane in lanes:
        lane.queries = 10
    alloc.advance(0.)
    for _ in range(10):
        for lane in lanes:
            lane.queries += 10
        assert alloc.advance(0.) == []
    assert len(alloc.active) == 2


def test_icc_separates_start_effects_from_chaos():
    rng = np.random.default_rng(3)
    start = rng.normal(size=(200, 1))
    assert repeats.icc(start + .05 * rng.normal(size=(200, 4))) > .95
    assert abs(repeats.icc(rng.normal(size=(200, 4)))) < .15
