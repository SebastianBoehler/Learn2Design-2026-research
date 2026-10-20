"""O2 photonics testbed (lab/transfer/o2_photonics). Needs .venv-o2 (invrs-gym); skipped elsewhere.

    .venv-o2/bin/python -m pytest -q lab/tests/test_o2_photonics.py
"""
from __future__ import annotations

import json

import numpy as np
import pytest

pytest.importorskip("invrs_gym")

from lab.transfer.o2_photonics import chains as C  # noqa: E402
from lab.transfer.o2_photonics import factory as F  # noqa: E402
from lab.transfer.o2_photonics import instances as I  # noqa: E402
from lab.transfer.o2_photonics import library as L  # noqa: E402
from lab.transfer.o2_photonics import problem as P  # noqa: E402
from lab.transfer.o2_photonics import runner as R  # noqa: E402

LAM = (1270.0, 1290.0)


def _sd():
    return P.seed_density(P.challenge(*LAM))


def test_instances_disjoint_in_either_order():
    arch = {frozenset(p) for p in I.ARCHIVE}
    assert not any(frozenset(p) in arch for p in I.TEST)
    assert frozenset(I.PILOT) not in arch and all(frozenset(I.PILOT) != frozenset(p) for p in I.TEST)


def test_pack_roundtrip_and_shape():
    rng = np.random.default_rng(0)
    rho = (rng.random((80, 80)) > 0.5).astype(np.float32)
    assert P.design_shape() == (80, 80)
    assert np.array_equal(P.unpack(P.pack(rho), rho.shape), rho)


def test_shuffle_keeps_values_and_border():
    sd = _sd()
    rho = P.binarize(np.random.default_rng(1).normal(size=(80, 80)) * 2, 16.0, sd)
    out = L.shuffle_free_pixels(rho, sd, 7)
    border = np.asarray(sd.fixed_solid) | np.asarray(sd.fixed_void)
    assert np.array_equal(out[border], rho[border])
    assert out.sum() == rho.sum() and not np.array_equal(out, rho)


def test_ranking_excludes_self_and_uses_mirror():
    rows = [{"lam1_nm": 1250.0, "lam2_nm": 1310.0, "best_metric": 0.1, "shape": [80, 80],
             "design_hex": P.pack(np.zeros((80, 80)))},
            {"lam1_nm": 1310.0, "lam2_nm": 1260.0, "best_metric": -1.0, "shape": [80, 80],
             "design_hex": P.pack(np.ones((80, 80)))}]
    ranked = L.ranked(L.entries(rows), (1250.0, 1310.0))
    assert ranked[0]["label"] == "donor:1310x1260:mirror"
    assert all(e["label"] != "donor:1250x1310" for e in ranked)


def test_gradient_finite_and_matches_fd():
    from lab.transfer.o2_photonics import fidelity
    row = fidelity.gradient_check([LAM], [0])[0]
    assert row["finite"] and row["rel_err"] < 0.05


def test_smoke_every_arm(tmp_path):
    """Tiny-budget CPU smoke of the factory and all four arms (about a minute)."""
    s = C.Settings(budget=14, parallel=2, candidates=4, rungs=(0, 2), check_every=2)
    rows = [F.solve(((1270.0, 1230.0), 1000, s)), F.solve(((1290.0, 1260.0), 1000, s))]
    archive = tmp_path / "archive.jsonl"
    archive.write_text("".join(json.dumps(r) + "\n" for r in rows))
    for arm in R.ARMS:
        res = R.run(arm, (1280.0, 1240.0), 0, s, str(archive))
        assert res["evaluations"] <= s.budget and res["evaluations"] >= s.budget - s.parallel
        assert res["curve"] and np.isfinite(res["best"]) and res["nonfinite_grads"] == 0
        if arm in ("library", "shuffled"):
            assert res["candidates"] and res["library_sha"]
            assert all(("shuffled" in c) == (arm == "shuffled") for c in res["candidates"])
        R.write(res, R.result_path(str(tmp_path / "runs"), arm, (1280.0, 1240.0), 0))
    assert len(list((tmp_path / "runs").glob("*/result.json"))) == 4
    from lab.transfer.o2_photonics import analyze as A
    res = A.load(str(tmp_path / "runs"))
    stats = {arm: A.arm_stats(res, arm) for arm in R.ARMS}
    pv = {f"library_vs_{b}": A.paired(res, "library", b) for b in ("cold", "restarts", "shuffled")}
    assert all(stats[a]["runs"] == 1 for a in R.ARMS) and pv["library_vs_cold"]["pairs"] == 1
    assert "verdict" in A.decide(stats, pv)
