"""score (noise units, verdicts), convergence, gap, explore and design coverage on synthetic raw results."""
import numpy as np

from lab.agentkit import convergence as CV
from lab.agentkit import curves
from lab.agentkit import design as D
from lab.agentkit import explore as E
from lab.agentkit import gap as G
from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import runs as RU
from lab.agentkit import score as S
from lab.tests.agentkit_fixtures import galvani, labdata, write_result  # noqa: F401

CASES = ["r3-c1", "r3-c2", "r3-c3", "r3-c4", "r3-c5", "r3-c7"]


def _batch(idea, shift, method=None):
    r = RU.submit(idea, method=method, cases=CASES)
    for k, rows in RU.batches().items():
        if k == r["batch"]:
            for j, row in enumerate(rows):
                v = -0.6 + shift + 0.01 * j
                write_result(P.RAW / k, row["key"], [(500.0, -0.2), (1100.0, v)])
    return r["batch"]


def test_score_noise_units(labdata, galvani, monkeypatch):  # noqa: F811
    monkeypatch.setattr(curves, "null_values", lambda name: {})  # no HX5 data: placeholder noise, lab BASE as control
    assert S.noise()["source"].startswith("placeholder")
    _batch("i000", 0.0)
    i = I.new("deeper", "h", ["multi-fidelity"], method=P.BASE_METHOD)
    b = _batch(i, -0.2)
    r = S.score(b)
    assert r["n_topologies"] == 6 and abs(r["d"] + 0.2) < 1e-9
    assert r["verdict"] == "deeper than BASE beyond noise"
    j = I.new("same", "h", ["multi-fidelity"], method=P.BASE_METHOD)
    r2 = S.score(_batch(j, 0.0))
    assert r2["verdict"] == "within noise" and "WITHIN NOISE" in S.text(r2)


def test_noise_from_hx5(monkeypatch):
    ref = {f"k{i}-s1": -0.6 for i in range(8)}
    null = {f"k{i}-s1": -0.6 + (0.05 if i % 2 else -0.05) for i in range(8)}
    monkeypatch.setattr(curves, "null_values", lambda n: ref if n == "screen-ref" else null)
    nz = S.noise()
    assert nz["n"] == 8 and abs(nz["sigma"] - np.std([0.05, -0.05] * 4, ddof=1)) < 1e-12


def test_missing_value_means_no_score(labdata, galvani, monkeypatch):  # noqa: F811
    monkeypatch.setattr(curves, "null_values", lambda name: {})
    _batch("i000", 0.0)
    i = I.new("x", "h", ["multi-fidelity"], method=P.BASE_METHOD)
    b = _batch(i, -0.1)
    (P.RAW / b / "r3-c2-s1" / "result.json").unlink()
    r = S.score(b)
    assert r["d"] is None and "r3-c2-s1" in r["missing"]


def test_convergence():
    cur = [(480.0, -0.1), (600.0, -0.4), (1000.0, -0.5), (1150.0, -0.55)]
    a = CV.analyse(cur, 1200)
    assert a["end"] == -0.55 and a["last_improvement_s"] == 1150.0 and a["stall_s"] == 50.0
    assert a["still_improving"] and a["checkpoints"] == {"15min": -0.4}
    flat = CV.analyse([(100.0, -0.3), (200.0, -0.5)], 1200)
    assert not flat["still_improving"] and flat["stall_s"] == 1000.0


def test_gap_reads_official():
    led = G.leaders()
    assert {"seament", "asuka", "wzyfromhust"} <= set(led) and led["asuka"][240] < -0.9


def test_explore_flags_concentration(labdata):  # noqa: F811
    for k in range(5):
        I.new(f"n{k}", "h", ["population-racing"])
    r = E.idea_space()
    assert r["families"]["population-racing"]["nodes"] == 5
    assert any("[concentration]" in w for w in r["warnings"]) and any("last 5" in w for w in r["warnings"])
    assert "learned-priors" in r["under_explored"] and "population-racing" not in r["under_explored"]


def test_design_basins(labdata, tmp_path):  # noqa: F811
    P.BOUNDS.mkdir(parents=True)
    (P.BOUNDS / "7.json").write_text("[[0, 0], [1, 1]]")
    eps = [dict(label=f"e{i}", case="r3-c1-s1", topology_seed=7, loss=-0.5, x=x)
           for i, x in enumerate([[0.1, 0.1], [0.11, 0.1], [0.9, 0.9]])]
    cov = D.coverage(eps, compute_bounds=False)["r3-c1"]
    assert cov["n_basins"] == 2 and cov["min_dist"] < 0.05 < cov["max_dist"]
    assert "bounds" in D.coverage([dict(eps[0], topology_seed=8), dict(eps[1], topology_seed=8)], False)["r3-c1"]["note"]


def test_budget_offline(labdata):  # noqa: F811
    from lab.agentkit import budget as B
    r = B.run(offline=True)
    assert r["lab_a100_h"] == 0.0 and r["caps"]["leonardo_account"] == "aifac_p02_1675"
    assert "lab A100-h booked" in B.text(r)


def test_score_at_horizon(labdata, galvani, monkeypatch):  # noqa: F811
    monkeypatch.setattr(curves, "null_values", lambda name: {})
    monkeypatch.setattr(curves, "null_values_at", lambda name, s: {})
    _batch("i000", 0.0)  # BASE curves: -0.2 at 500 s, nothing before
    i = I.new("early", "h", ["starts-transfer"], method=P.BASE_METHOD)
    r = RU.submit(i, cases=CASES)
    for j, row in enumerate(RU.batches()[r["batch"]]):
        pts = [(1100.0, -0.6)] if j == 0 else [(300.0, -0.5), (1100.0, -0.6)]
        write_result(P.RAW / r["batch"], row["key"], pts)
    at600 = S.score(r["batch"], 600)
    assert at600["horizon_s"] == 600 and at600["none_by"]["method"] == ["r3-c1-s1"]
    assert at600["n_topologies"] == 5 and abs(at600["d"] + 0.3) < 1e-9
    at400 = S.score(r["batch"], 400)  # BASE has nothing yet: no pairs, no score, and it says why
    assert at400["d"] is None and len(at400["none_by"]["base"]) == 6
    assert "no feasible full-fidelity value by 400 s" in S.text(at400)
    assert S.score(r["batch"], 5000)["horizon_s"] == r["budget"]
