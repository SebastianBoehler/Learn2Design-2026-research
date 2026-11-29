"""lab lit and lab review: literature links, author tracking and the advisory anti-narrowing checks."""
import pytest

from lab.agentkit import __main__ as M
from lab.agentkit import curves
from lab.agentkit import ideas as I
from lab.agentkit import lit as L
from lab.agentkit import review as R
from lab.tests.agentkit_fixtures import labdata  # noqa: F401


@pytest.fixture(autouse=True)
def _no_hx5(monkeypatch):
    ref = {f"k{i}-s1": -0.6 for i in range(12)}
    monkeypatch.setattr(curves, "null_values", lambda n: ref if n == "screen-ref" else
                        {k: v + (0.05 if i % 2 else -0.05) for i, (k, v) in enumerate(ref.items())})


def test_lit_and_author(labdata, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LAB_AUTHOR", "codex gpt-5")
    i = I.new("tempering", "replica exchange finds other basins", ["stochastic-dynamics"])
    assert I.nodes()[i]["author"] == "codex gpt-5"
    s = L.add("Parallel tempering", "https://doi.org/10.1039/B509983H", "exchanges escape local minima",
              ["stochastic-dynamics"], [i])
    with pytest.raises(SystemExit, match="already"):
        L.add("dup", "https://doi.org/10.1039/b509983h", "x")
    with pytest.raises(SystemExit):
        L.add("x", "y", "", [])
    assert L.by_idea() == {i: [s]} and s in L.by_family()["stochastic-dynamics"]
    r = R.checks(design=False)
    assert r["families"]["stochastic-dynamics"]["lit"] == 1 and "no-literature" not in r["warnings"]


def test_tunnelling_noise_chasing_and_incumbent(labdata):  # noqa: F811
    root = I.new("racing v1", "h", ["population-racing"])
    I.record_result(root, "screen", "b1", dict(d=-0.03, se=0.023, verdict="within noise"))
    kids = [I.new(f"v{k}", "beats the parent", ["population-racing"], parents=[root]) for k in range(5)]
    I.record_result(kids[0], "screen", "b2", dict(d=-0.05, se=0.023, verdict="within noise"))
    I.close(kids[1], "rejected", "within noise at 1200 s")
    w = R.checks(design=False)["warnings"]
    assert "tunnelling" in w and "one-family" in w and "noise-chasing" in w
    assert "incumbent-comparison" in w and "untried-families" in w
    rec = R.checks(design=False)["recommendation"]
    assert any(x.startswith("DIVERGE") for x in rec)


def test_deepen_recommendation(labdata):  # noqa: F811
    a = I.new("flow starts", "h", ["learned-priors"])
    I.record_result(a, "screen", "b1", dict(d=-0.12, se=0.023, verdict="deeper than BASE beyond noise"))
    assert any(x.startswith("DEEPEN") for x in R.checks(design=False)["recommendation"])


def test_cli_json_and_author_anywhere(labdata, capsys):  # noqa: F811
    M.main(["idea", "new", "x", "--hypothesis", "h", "--family", "diversity-qd", "--author", "t3 sonnet", "--json"])
    out = capsys.readouterr().out
    assert '"author": "t3 sonnet"' in out
    M.main(["review", "--no-design", "--json"])
    assert '"recommendation"' in capsys.readouterr().out


def test_external_evidence_counts_horizon(labdata):  # noqa: F811
    i = I.new("anneal40", "annealing beats racing at 4 h", ["stochastic-dynamics"])
    I.evidence(i, 14400, "anneal40 - global40 +0.04 (CI -0.03..+0.11)", "docs/research/2026-11-29-gs1-result.md", 0.04)
    I.close(i, "rejected", "level with racing at 4 h")
    r = R.checks(design=False)
    assert r["families"]["stochastic-dynamics"]["max_budget"] == 14400
    assert "short-horizon-rejections" not in r["warnings"]
    assert "external, max 14400 s" in I.line(I.nodes()[i])
    with pytest.raises(SystemExit):
        I.evidence(i, 1200, "", "x")


def test_collapse_by_power_route(labdata, monkeypatch):  # noqa: F811
    import json
    from lab.agentkit import design as D
    from lab.agentkit import paths as P
    eps = [dict(label=f"b002-i016-screen/r3-c1-s{k}", case=f"r3-c1-s{k}", topology_seed=7, loss=-0.6, x=[k, 1.0])
           for k in range(4)]
    monkeypatch.setattr(D, "endpoints", lambda *a, **k: eps)
    P.DIAG.mkdir(parents=True, exist_ok=True)
    for k, e in enumerate(eps):  # three share one route, one differs
        d = dict(n_hard_at_limit=4, legs_gt3MW=2, series3=0, top_legs=["a", "b", "c" if k == 3 else "x"],
                 top_leg_MW=[3.5, 3.4, 2.0])
        (P.DIAG / f"{D.diag_key(e)}.json").write_text(json.dumps(d))
    c = R.collapse()
    assert c["by"] == "power route" and c["endpoints"] == 4 and c["basins"] == 2 and c["ratio"] == 0.5
