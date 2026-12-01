"""Primary 1,200-s horizon, the 300-s filter, the pass gate and the early-polish-only label (gate.py, Dec 1)."""
import pytest

from lab.agentkit import __main__ as M
from lab.agentkit import confirm as CF
from lab.agentkit import curves
from lab.agentkit import gate as G
from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import review as R
from lab.agentkit import runs as RU
from lab.agentkit import score as S
from lab.tests.agentkit_fixtures import galvani, labdata, write_result  # noqa: F401

CASES = ["r3-c1", "r3-c2", "r3-c3", "r3-c4", "r3-c5", "r3-c7"]
DEEP, LEVEL = G.DEEPER, G.LEVEL


def _batch(idea, at300, at1100):
    r = RU.submit(idea, method=None if idea == "i000" else P.BASE_METHOD, cases=CASES)
    for j, row in enumerate(RU.batches()[r["batch"]]):
        write_result(P.RAW / r["batch"], row["key"], [(250.0, at300 + 0.01 * j), (1100.0, at1100 + 0.01 * j)])
    return r["batch"]


@pytest.fixture
def nonull(monkeypatch):
    monkeypatch.setattr(curves, "null_values", lambda name: {})
    monkeypatch.setattr(curves, "null_values_at", lambda name, s: {})


def test_horizons_per_stage():
    assert G.primary_s("screen", 1200) == 1200 and G.also_s("screen", 1200) == [300]
    assert G.primary_s("screen", 3600) == 1200  # a longer screen is still judged at 1,200 s
    assert G.primary_s("screen", 300) == 300 and G.also_s("screen", 300) == []  # smoke: no filter below
    assert G.primary_s("confirm", 1800) == 1800 and G.also_s("confirm", 1800) == [1200, 300]
    assert G.primary_s("r4", 14400) == 14400


def test_decide_gate_and_label():
    p = dict(d=-0.01, verdict=LEVEL, horizon_s=1200)
    f = dict(d=-0.12, verdict=DEEP, horizon_s=300)
    g = G.decide(p, f)
    assert g["gate"] == "pending" and g["label"] == "early-polish-only"
    deeper_valleys = dict(valley=-0.05, ci=dict(valley=[-0.08, -0.02]), null_valley=0.0, null_valley_ci=[-0.02, 0.02])
    assert G.decide(p, f, deeper_valleys)["gate"] == "pass"
    inside_null = dict(deeper_valleys, valley=-0.015, ci=dict(valley=[-0.03, -0.001]))
    assert G.decide(p, f, inside_null)["gate"] == "fail"  # below 0 but not beyond the null's interval
    assert G.decide(dict(p, verdict="shallower than BASE beyond noise"), None, deeper_valleys)["gate"] == "fail"
    g = G.decide(dict(p, d=-0.08, verdict=DEEP), f)
    assert g["gate"] == "pass" and g["label"] is None
    assert G.decide(None, f)["gate"] == "none"


def test_score_default_primary_then_filter(labdata, galvani, nonull):  # noqa: F811
    _batch("i000", -0.2, -0.6)
    i = I.new("fast route", "h", ["population-racing"], method=P.BASE_METHOD)
    b = _batch(i, -0.5, -0.6)  # 0.3 deeper at 300 s, level at 1,100 s
    r = S.score_horizons(b)
    assert r["horizon_s"] == 1200 and abs(r["d"]) < 1e-9 and r["verdict"] == LEVEL
    assert r["horizons"]["300"]["verdict"] == DEEP
    assert r["gate"]["label"] == "early-polish-only" and r["gate"]["gate"] == "pending"
    txt = S.text_horizons(r)
    assert txt.index("PRIMARY") < txt.index("at 300 s") < txt.index("LABEL early-polish-only")


def test_score_cli_records_primary_last_and_review_warns(labdata, galvani, nonull):  # noqa: F811
    _batch("i000", -0.2, -0.6)
    i = I.new("fast route", "h", ["population-racing"], method=P.BASE_METHOD)
    b = _batch(i, -0.5, -0.6)
    r, txt = M.dispatch(M._p().parse_args(["score", b, "--record"]))
    n = I.nodes()[i]
    assert [x["stage"] for x in n["results"]] == ["screen@300", "screen"]
    assert I.last_score(n)["gate"] == "pending" and I.last_score(n)["label"] == "early-polish-only"
    assert G.node(n)["label"] == "early-polish-only"
    rv = R.checks(design=False)
    assert "early-polish-only" in rv["warnings"] and i in rv["warnings"]["early-polish-only"]
    assert any(x.startswith("CHECK") for x in rv["recommendation"])
    with pytest.raises(SystemExit, match="gate is pending"):
        CF.request(i, "deep at 300 s")
    I.record_basins(i, "screen", b, dict(d=0.0, valley=-0.06, polish=0.06, ci=dict(valley=[-0.09, -0.03]),
                                         null_valley=0.0, null_valley_ci=[-0.02, 0.02], horizon_s=1200))
    assert G.node(I.nodes()[i])["gate"] == "pass"
    assert CF.request(i, "level at 1,200 s, valley changes deeper", dry=True)["gate"]["gate"] == "pass"


def test_at_flag_keeps_single_horizon_output(labdata, galvani, nonull):  # noqa: F811
    _batch("i000", -0.2, -0.6)
    i = I.new("x", "h", ["starts-transfer"], method=P.BASE_METHOD)
    b = _batch(i, -0.5, -0.7)
    r, _ = M.dispatch(M._p().parse_args(["score", b, "--at", "300", "--record"]))
    assert r["horizon_s"] == 300 and "horizons" not in r and "gate" not in r
    assert I.nodes()[i]["results"][-1]["stage"] == "screen@300"


def test_selection_schedule_only_warning(labdata):  # noqa: F811
    for k in range(5):
        I.new(f"pick{k}", "h", ["population-racing"] if k % 2 else ["local-refinement"])
    assert "selection-schedule-only" in R.checks(design=False)["warnings"]
    I.new("new starts", "h", ["starts-transfer"])
    assert "selection-schedule-only" not in R.checks(design=False)["warnings"]
