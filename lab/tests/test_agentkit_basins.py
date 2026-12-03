"""lab basins: polish vs valley-change split on synthetic endpoints with known power-route basins."""
import json

import numpy as np
import pytest

from lab.agentkit import __main__ as M
from lab.agentkit import basins as BS
from lab.agentkit import curves
from lab.agentkit import design as D
from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import review as R
from lab.agentkit import runs as RU
from lab.tests.agentkit_fixtures import galvani, labdata, write_result  # noqa: F401

CASES = ["r3-c1", "r3-c2", "r3-c3", "r3-c4", "r3-c5", "r3-c7"]
ROUTE_A = dict(n_hard_at_limit=4, legs_gt3MW=2, series3=1, top_legs=["a|b", "c|d", "e|f"], top_leg_MW=[3.5, 3.5, 1.6],
               hard_MW=[["a", 3.5], ["b", 3.5], ["c", 3.5], ["d", 3.5], ["e", 1.6], ["f", 1.6]])
ROUTE_B = dict(n_hard_at_limit=2, legs_gt3MW=1, series3=0, top_legs=["g|h", "c|d"], top_leg_MW=[3.5, 2.0],
               hard_MW=[["g", 3.5], ["h", 3.5], ["c", 2.0], ["d", 2.0]])


@pytest.fixture(autouse=True)
def _no_hx5(monkeypatch, tmp_path):
    monkeypatch.setattr(curves, "null_values", lambda name: {})
    monkeypatch.setitem(P.NOISE, "null_dir", tmp_path / "no-hx5")


def _diag(x, seed, row):
    P.DIAG.mkdir(parents=True, exist_ok=True)
    e = dict(x=x, topology_seed=seed)
    (P.DIAG / f"{D.diag_key(e)}.json").write_text(json.dumps(row))


def _batch(idea, values, routes, xs):
    b = RU.submit(idea, method=None if idea == "i000" else P.BASE_METHOD, cases=CASES)["batch"]
    for j, row in enumerate(RU.batches()[b]):
        write_result(P.RAW / b, row["key"], [(500.0, -0.2), (1100.0, values[j])], x=xs[j], seed=100 + j)
        _diag(xs[j], 100 + j, routes[j])
    return b


def _setup(polish):
    """BASE in route A everywhere; the idea gains -0.1 on every topology, in A (polish) or B (valley change)."""
    base = [-0.6] * 6
    _batch("i000", base, [ROUTE_A] * 6, [[0.1 * j, 0.5] for j in range(6)])
    i = I.new("idea", "h", ["multi-fidelity"], method=P.BASE_METHOD)
    routes = [ROUTE_A if polish(j) else ROUTE_B for j in range(6)]
    b = _batch(i, [-0.7] * 6, routes, [[0.1 * j, 0.9] for j in range(6)])
    return i, b


def test_route_of_cuts():
    assert BS.route_of(ROUTE_A) == ((4, 2, 1), ("a|b", "c|d", "e|f"))
    assert BS.route_of(ROUTE_A, core=True) == ((4, 2, 1), ("a|b", "c|d"))


def test_overlap_is_scale_free():
    a = dict(hard_MW=[["x", 3.5], ["y", 1.0]])
    assert abs(BS.overlap(a, dict(hard_MW=[["x", 7.0], ["y", 2.0]])) - 1) < 1e-12
    assert abs(BS.overlap(ROUTE_A, ROUTE_B) - 2 * min(3.5 / 17.2, 2 / 11)) < 1e-12  # shared c, d only
    assert BS.overlap(a, dict(hard_MW=[])) is None


def test_explicit_route_criterion(labdata, galvani):  # noqa: F811
    i, b = _setup(lambda j: j % 2 == 0)
    r = BS.run(b, criterion="route", compute=False)
    assert r["criterion"] == "route" and r["split"]["n_same"] == 3


def test_split_is_additive_and_known():
    topo = [[(-0.1, True)], [(-0.2, False)], [(0.05, False)], [(-0.05, True)]]
    s = BS._stats(topo)
    assert abs(s["polish"] + s["valley"] - s["d"]) < 1e-12
    assert abs(s["polish"] - (-0.15 / 4)) < 1e-12 and abs(s["valley"] - (-0.15 / 4)) < 1e-12
    assert s["share_same"] == 0.5 and abs(s["mean_d_same"] + 0.075) < 1e-12
    assert abs(s["valley_deeper"] + 0.05) < 1e-12 and abs(s["valley_shallower"] - 0.0125) < 1e-12


def test_all_polish(labdata, galvani):  # noqa: F811
    i, b = _setup(lambda j: True)
    r = BS.run(b, compute=False)
    s = r["split"]
    assert r["criterion"] == "share" and s["n_same"] == 6 and abs(s["polish"] + 0.1) < 1e-9 and s["valley"] == 0
    assert abs(s["polish_fraction"] - 1) < 1e-9 and "polish carries 100%" in BS.text(r)


def test_recorded_basin_pairs_use_recorded_controls(labdata):  # noqa: F811
    key = "r3-c1-s1"
    batches = (("b001-i000-screen-leo", "i000", False, -0.5),
               ("b002-i000-screen-leo", "i000", True, -0.6),
               ("b003-i001-screen-leo", "i001", True, -0.7))
    for j, (batch, idea, record, value) in enumerate(batches):
        P.append_jsonl(P.RUNS, dict(batch=batch, key=key, idea=idea, stage="screen", budget=1200,
                                    cluster="leonardo", job=str(j + 1), optimizer_seed=1, record=record))
        x = [0.1 * j, 0.5]
        write_result(P.RAW / batch, key, [(1100.0, value)], x=x, seed=100)
        _diag(x, 100, ROUTE_A)
    result = BS.run(batches[-1][0], compute=False)
    assert result["split"]["n_pairs"] == 1
    assert result["split"]["d"] == pytest.approx(-0.1)
    assert result["pairs"][0]["control"].startswith(batches[1][0])


def test_recorded_null_skips_disjoint_batches(labdata):  # noqa: F811
    for j, case in enumerate(("r3-c1", "r3-c2", "r3-c2")):
        batch, key = f"b00{j + 1}-i000-screen-leo", f"{case}-s1"
        P.append_jsonl(P.RUNS, dict(batch=batch, key=key, idea="i000", stage="screen", budget=1200,
                                    cluster="leonardo", job=str(j + 1), optimizer_seed=1, record=True))
        x = [0.1 * j, 0.5]
        write_result(P.RAW / batch, key, [(1100.0, -0.5 - 0.1 * j)], x=x, seed=100)
        _diag(x, 100, ROUTE_A)
    result = BS.null_reference(compute=False, cluster="leonardo", record=True)
    assert result["split"]["n_pairs"] == 1
    assert result["source"] == "leonardo null: BASE b003-i000-screen-leo vs BASE b002-i000-screen-leo"


def test_valley_change_with_ci(labdata, galvani):  # noqa: F811
    i, b = _setup(lambda j: j < 2)
    s = BS.run(b, compute=False)["split"]
    assert s["n_same"] == 2 and s["n_valley"] == 4 and s["n_valley_deeper"] == 4
    assert abs(s["valley"] + 0.4 / 6) < 1e-9 and abs(s["polish"] + 0.2 / 6) < 1e-9
    lo, hi = s["ci"]["share_same"]
    assert lo <= 1 / 3 <= hi


def test_unit_fallback_without_diagnostics(labdata, galvani, monkeypatch):  # noqa: F811
    i, b = _setup(lambda j: True)
    for f in P.DIAG.glob("*.json"):
        f.unlink()
    P.BOUNDS.mkdir(parents=True, exist_ok=True)
    for j in range(6):
        (P.BOUNDS / f"{100 + j}.json").write_text(json.dumps([[0, 0], [1, 1]]))
    r = BS.run(b, compute=False)
    assert r["criterion"] == "unit" and r["split"]["n_same"] == 0  # 0.4 apart in the 2nd coordinate
    assert all(np.isclose(p["dist"], np.sqrt(0.08)) for p in r["pairs"])


def test_record_tree_and_review(labdata, galvani):  # noqa: F811
    i, b = _setup(lambda j: True)
    M.main(["basins", b, "--no-compute", "--record"])
    n = I.nodes()[i]
    assert I.last_basins(n)["n_same"] == 6 and "polish -0.100" in I.line(n)
    rv = R.checks(design=False)
    assert "gain-mostly-polish" in rv["warnings"] and i in rv["warnings"]["gain-mostly-polish"]
    j, b2 = _setup(lambda k: False)
    M.main(["basins", b2, "--no-compute", "--record"])
    rv = R.checks(design=False)
    assert any(j in x for x in rv["notes"]) and j not in rv["warnings"]["gain-mostly-polish"]


def test_null_reference(labdata, tmp_path):  # noqa: F811
    raw = P.NOISE["null_dir"] / "raw"
    for j, c in enumerate(CASES):
        for name, v, route, x in (("screen-ref", -0.6, ROUTE_A, [0.1, 0.5]),
                                  ("screen-null", -0.65, ROUTE_A if j % 2 else ROUTE_B, [0.2, 0.5])):
            write_result(raw / name, f"{c}-s1", [(500.0, -0.2), (1100.0, v)], x=[x[0] + j, x[1]], seed=200 + j)
            _diag([x[0] + j, x[1]], 200 + j, route)
    r = BS.null_reference("route", compute=False)
    assert r["split"]["n_pairs"] == 6 and r["split"]["n_same"] == 3 and abs(r["split"]["d"] + 0.05) < 1e-9


def test_null_reference_off_galvani_uses_two_onc_cluster_base_batches(labdata):  # noqa: F811
    """Leonardo's null is its own two BASE batches, never Galvani's HX5 rerun; one batch alone gives none."""
    for n, (b, routes, v) in enumerate((("b001-i000-screen-leo", [ROUTE_A] * 6, -0.6),
                                        ("b002-i000-screen-leo", [ROUTE_A, ROUTE_B] * 3, -0.62))):
        for j, c in enumerate(CASES):
            key = f"{c}-s1"
            P.append_jsonl(P.RUNS, dict(batch=b, key=key, idea="i000", stage="screen", budget=1200, kind="search",
                                        cluster="leonardo", job=str(1000 * n + j), optimizer_seed=1))
            x = [0.1 * j + n, 0.5]
            write_result(P.RAW / b, key, [(500.0, -0.2), (1100.0, v)], x=x, seed=300 + j)
            _diag(x, 300 + j, routes[j])
        if n == 0:
            assert BS.null_reference("route", compute=False, cluster="leonardo") is None
    r = BS.null_reference("route", compute=False, cluster="leonardo")
    assert r["cluster"] == "leonardo" and "b002-i000-screen-leo vs BASE b001-i000-screen-leo" in r["source"]
    assert r["split"]["n_pairs"] == 6 and r["split"]["n_same"] == 3
    assert BS.null_reference("route", compute=False, cluster="ferranti") is None
