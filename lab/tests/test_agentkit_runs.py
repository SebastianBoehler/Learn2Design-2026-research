"""run submit / confirm guardrails with a fake Galvani backend (no network)."""
import json

import pytest

from lab.agentkit import confirm as CF
from lab.agentkit import guard
from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import runs as RU
from lab.tests.agentkit_fixtures import galvani, labdata  # noqa: F401

BASE = P.BASE_METHOD
DEEPER = "deeper than BASE beyond noise"


def test_submit_records_identity_and_status(labdata, galvani):  # noqa: F811
    i = I.new("base copy", "same code is null", ["population-racing"], method=BASE)
    r = RU.submit(i, cases=["r3-c1", "fx-c2"])
    assert r["batch"] == "b001-i001-screen" and len(r["submitted"]) == 2 and r["still_queued"] == 0
    rows = RU.registry()
    assert {x["key"] for x in rows} == {"r3-c1-s1", "fx-c2-s1"}
    assert all(x["method_sha256"] == P.BASE_SHA and x["source_id"] == "test" and x["budget"] == 1200 for x in rows)
    assert all(j["name"].startswith(("r3-c1", "fx-c2")) for j in galvani.jobs.values())
    assert I.nodes()[i]["status"] == "screening"
    st = RU.status()
    assert st["b001-i001-screen"]["done"]
    led = json.loads(P.LEDGER.read_text())
    assert sum(v["a100_h"] for v in led.values()) == 1.0


def test_caps_queue_locally_and_pump(labdata, galvani, monkeypatch):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    galvani.running = 35
    r = RU.submit(i, cases=["r3-c1", "r3-c2", "r3-c3"])
    assert len(r["submitted"]) == 1 and r["still_queued"] == 2  # 35 running + 1 = cap 36
    galvani.running = 36
    assert RU.pump()["submitted"] == []
    galvani.running = 0
    monkeypatch.setattr(P, "LAB_MAX", 2)
    p = RU.pump(st={})  # nothing terminal yet: the first job counts as in flight
    assert len(p["submitted"]) == 1 and p["queued"] == 1
    st = RU.status()
    assert st[r["batch"]]["states"] == {"COMPLETED": 3}


def test_room(labdata):  # noqa: F811  (pins GALVANI_CAP 36, LAB_MAX 34)
    assert guard.galvani_room(36, 0) == 0 and guard.galvani_room(40, 0) == 0
    assert guard.galvani_room(30, P.LAB_MAX - 2) == 2


def test_guards():
    with pytest.raises(SystemExit):
        guard.name_ok("b001-fusion-fulltargets045")
    with pytest.raises(SystemExit):
        guard.leonardo_account("aifac_p02_1636")
    assert guard.leonardo_account("aifac_p02_1675")
    with pytest.raises(SystemExit):
        guard.own_jobs(["1", "2"], ["1"])


def test_confirm_only_via_confirm_and_limited(labdata, galvani):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    with pytest.raises(SystemExit, match="lab confirm"):
        RU.submit(i, stage="confirm")
    with pytest.raises(SystemExit, match="screen"):
        CF.request(i, "looks good")
    I.record_result(i, "screen", "b000", dict(d=-0.05, ci=[-0.1, 0.0], verdict="within noise"))
    with pytest.raises(SystemExit, match="gate is pending"):  # level at 1,200 s and no basins split yet
        CF.request(i, "screen d -0.05")
    I.record_result(i, "screen", "b000", dict(d=-0.08, ci=[-0.12, -0.04], verdict=DEEPER))
    with pytest.raises(SystemExit, match="reason"):
        CF.request(i, "")
    out = CF.request(i, "screen d -0.08")
    assert out["base"]["batch"].startswith("b001-i000-confirm") and len(out["method"]["runs"]) == 20
    assert len(RU.registry()) + len(RU.queued()) == 40
    assert CF.total_requests() == 1
    CF.request(i, "second look")
    with pytest.raises(SystemExit, match="2/2"):
        CF.request(i, "third")
    assert sum(r["stage"] == "confirm" for rs in RU.batches().values() for r in rs[:1]) == 3  # BASE once


def test_closed_node_cannot_run(labdata, galvani):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    I.close(i, "abandoned", "superseded")
    with pytest.raises(SystemExit, match="closed"):
        RU.submit(i)


def test_watch_stops_when_done(monkeypatch):
    from lab.agentkit import runs as RU
    seq = iter([{"b": dict(done=False)}, {"b": dict(done=True)}])
    monkeypatch.setattr(RU, "status", lambda *a, **k: next(seq))
    monkeypatch.setattr(RU, "queued", lambda: [])
    slept = []
    r = RU.watch(every=7, sleep=slept.append)
    assert r == dict(ticks=2, reason="all done") and slept == [7]


def test_prioritize_reorders_queue(labdata, monkeypatch):  # noqa: F811
    from lab.agentkit import paths as P
    from lab.agentkit import runs as RU
    for b in ("b1", "b2", "b3"):
        for k in ("x", "y"):
            P.append_jsonl(P.QUEUE, dict(batch=b, key=k, idea="i000"))
    assert [q["batch"] for q in RU.queued()][:2] == ["b1", "b1"]
    RU.prioritize("b3")
    RU.prioritize("b2")
    assert [q["batch"] for q in RU.queued()] == ["b2", "b2", "b3", "b3", "b1", "b1"]


def test_confirm_uses_node_kind_and_refusals_do_not_count(labdata, galvani, tmp_path, monkeypatch):  # noqa: F811
    from lab.agentkit import cluster as C
    fake = C.submit

    def per_method_sha(task, name, kind, rel, *a, **k):  # the fake returns each staged method's own hash
        jid, _ = fake(task, name, kind, rel, *a, **k)
        return jid, next(r["method_sha256"] for r in P.read_jsonl(P.QUEUE) if r["method_remote"] == rel)
    monkeypatch.setattr(C, "submit", per_method_sha)
    runner = tmp_path / "runner.py"
    runner.write_text("import subprocess\nprint('a runner, not a search(ctx) module')\n")  # sandbox refuses as search
    i = I.new("runner idea", "h", ["restarts-portfolio"], method=runner, kind="runner")
    I.record_result(i, "screen", "b000", dict(d=-0.08, verdict=DEEPER))
    assert CF.request(i, "deep at 1,200 s", dry=True)["kind"] == "runner"
    out = CF.request(i, "deep at 1,200 s")  # no --kind: the node's runner kind, not the old search default
    assert RU.batches()[out["method"]["batch"]][0]["kind"] == "runner" and CF.used_calls(I.nodes()[i]) == 1
    with pytest.raises(SystemExit, match="sandbox"):  # refused before submission: not logged, not counted
        CF.request(i, "wrong kind on purpose", kind="search")
    assert CF.used_calls(I.nodes()[i]) == 1
    j = I.new("search idea", "h", ["starts-transfer"], method=BASE)
    I.record_result(j, "screen", "b000", dict(d=-0.08, verdict=DEEPER))
    real = RU.submit

    def boom(*a, **k):
        if k.get("dry") or a[0] == "i000":
            return real(*a, **k)
        raise SystemExit("cluster said no")
    RU.submit = boom
    try:
        with pytest.raises(SystemExit, match="cluster said no"):
            CF.request(j, "submission fails after the request is logged")
    finally:
        RU.submit = real
    n = I.nodes()[j]
    assert [c["action"] for c in n["confirms"]] == ["request", "withdrawn"] and CF.used_calls(n) == 0
    assert RU.submit(i, cases=["r3-c1"], dry=True)["runs"]  # run submit also takes the node's kind (no refusal)
