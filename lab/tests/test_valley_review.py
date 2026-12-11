"""Checks added in the Dec 11 fidelity review of lab/valley against the VALLEY paper."""
import sys
import types

import numpy as np
import pytest

from lab.valley import evaluator
from lab.valley.lanes import Lane, Sample
from lab.valley.runner import parser
from lab.valley.step import KAPPA, AdamStep, Proposal, saddle_free_step


def test_predicted_decrease_is_the_damped_model_decrease():
    # m = (-g.p + mu |p|^2) / 2 equals -(g.p + p.H p / 2) for H = Q|L|Q' + gg'/kappa,
    # so the paper's m is consistent with the damped step matrix.
    rng = np.random.default_rng(7)
    q, _ = np.linalg.qr(rng.normal(size=(5, 5)))
    values, g = rng.normal(size=5), rng.normal(size=5)
    model = (q * np.maximum(np.abs(values), 1e-12)) @ q.T + np.outer(g, g) / KAPPA
    for radius in (1e-3, 1e3):
        p, mu = saddle_free_step(q, values, g, radius)
        assert Proposal.from_trial(p, g, mu).prediction == pytest.approx(-(g @ p + .5 * p @ model @ p), rel=1e-9)


def lane_with(step):
    lane = Lane(0, np.zeros(2), step, np.random.default_rng(0), 3e-8)
    lane.consume(lane.propose(), Sample(np.zeros(2), 1., np.ones(2), 1., 0., True), 1)
    return lane


def test_plain_adam_moves_on_every_finite_trial_without_radius_or_probes():
    lane = lane_with(AdamStep(2, lr=1., clip=1.))
    query = lane.propose()
    assert np.linalg.norm(query.y) > lane.radius  # no trust-region cap
    accepted, rho = lane.consume(query, Sample(query.y, 2., np.ones(2), 2., 0., True), 2)
    assert accepted and rho is None and lane.current.loss == 2.  # uphill still moves
    query = lane.propose()
    accepted, _ = lane.consume(query, Sample(query.y, np.inf, np.ones(2), np.inf, 0., True), 3)
    assert not accepted and lane.pending is None and lane.current.loss == 2.


def test_trust_adam_keeps_the_valley_acceptance():
    lane = lane_with(AdamStep(2, lr=1., clip=1., mode="trust"))
    query = lane.propose()
    assert np.linalg.norm(query.y) <= lane.radius * (1 + 1e-12)
    accepted, _ = lane.consume(query, Sample(query.y, 2., np.ones(2), 2., 0., True), 2)
    assert not accepted


def test_runner_defaults_follow_the_paper():
    args = parser().parse_args(["--topology-seed", "1", "--optimizer-seed", "1", "--budget", "1", "--out", "x"])
    assert args.adam_mode == "plain" and args.finalist_queries == 0
    assert args.rungs == (500, 1000, 2000, 4000) and args.lanes == 48


def test_fast_core_falls_back_to_cluster_package(monkeypatch):
    fake = types.ModuleType("differometor_fast")
    monkeypatch.setitem(sys.modules, "difo", None)  # import difo -> ModuleNotFoundError
    monkeypatch.setitem(sys.modules, "differometor_fast", fake)
    assert evaluator.import_fast_core() is fake


def test_pool_excludes_the_target_orbit(tmp_path):
    import json

    from lab.valley.starts import load_pool, orbit, reflect_topology

    donor, other = "AFCEDGEHB-LSDHSLDHDHLS", "AAAAAAAAA-LSDHSLDHDHLS"
    path = tmp_path / "donors.json"
    path.write_text(json.dumps({"entries": [dict(topology=t, loss=loss, kv={}) for t, loss in
                                            ((donor, -1.), (other, -.8), ("BBBBBBBBB-LSDHSLDHDHLS", -.7))]}))
    target = reflect_topology(donor)  # same orbit as the best donor
    pool, record = load_pool(path, 2, orbit(target))
    assert [row["topology"] for row in pool] == [other, "BBBBBBBBB-LSDHSLDHDHLS"]
    assert record["excluded_orbit"] == orbit(donor)
    assert load_pool(path, 2)[0][0]["topology"] == donor


def test_default_placement_uses_rotations_only():
    from lab.valley.starts import placement, placements, reflect_topology

    donor = "AFCEDGEHB-LSDHSLDHDHLS"
    for target in (reflect_topology(donor), *[row[0] for row in placements(donor)]):
        placed, mirrored, turns = placement(target, donor)
        assert not mirrored and placed == placements(donor)[turns][0]
