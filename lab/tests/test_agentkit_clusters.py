"""Multi-cluster lab runs: routing, per-cluster caps and ledgers, and scores that never pair across clusters."""
import json

import pytest

from lab.agentkit import backends as BK
from lab.agentkit import curves
from lab.agentkit import guard
from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import remote
from lab.agentkit import runs as RU
from lab.agentkit import score as S
from lab.tests.agentkit_fixtures import FakeGalvani, galvani, labdata, write_result  # noqa: F401

BASE = P.BASE_METHOD


class FakeRemote(FakeGalvani):
    def __init__(self, name, start):
        super().__init__()
        self.name, self.next, self.pending = name, start, 0

    def ours(self):  # our jobs on the cluster include the lab jobs it already took
        return self.running + len(self.jobs), self.pending, []

    def identity(self, write=True):
        return dict(differences=[], source_id=f"src-{self.name}", same_as_hx5=False, same_as_galvani=True)

    def problems(self, rec):
        return []

    def secs(self, el):
        return remote.secs(el)


@pytest.fixture
def leo(monkeypatch, galvani):  # noqa: F811
    fakes = {"leonardo": FakeRemote("leonardo", 65000000), "ferranti": FakeRemote("ferranti", 100)}
    real = BK.get
    monkeypatch.setattr(BK, "get", lambda n: fakes[n] if n in fakes else real(n))
    return fakes


def test_config_and_guards():
    assert set(P.CLUSTERS) == {"leonardo", "ferranti"}
    assert P.CLUSTERS["leonardo"]["account"] == "aifac_p02_1675"
    assert guard.cluster_room(0, 10, 24, 40) == 24 and guard.cluster_room(20, 38, 24, 40) == 2
    assert guard.cluster_room(24, 0, 24, 40) == 0
    with pytest.raises(SystemExit):
        remote.Remote("leonardo", dict(P.CLUSTERS["leonardo"], account="aifac_p02_1636"))
    assert remote.secs("1-01:00:00") == 90000 and remote.secs("35:10") == 2110 and remote.secs("") == 0
    for cl in P.CLUSTERS:
        env = (P.ROOT / f"lab/agentkit/{cl}/cluster.env").read_text()
        job = (P.ROOT / f"lab/agentkit/{cl}/job.sbatch").read_text()
        acct = P.CLUSTERS[cl]["account"]
        assert f"ACCOUNT={acct}" in env and f"#SBATCH --account={acct}" in job and "aifac_p02_1636" not in env + job
        assert P.CLUSTERS[cl]["remote_root"] in env and P.CLUSTERS[cl]["remote_root"] in job


def test_submit_on_cluster_records_cluster_and_ledger(labdata, leo):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    r = RU.submit(i, cases=["r3-c1", "fx-c2"], cluster="leonardo")
    assert r["batch"] == "b001-i001-screen-leo" and len(r["submitted"]) == 2
    rows = RU.registry()
    assert {x["cluster"] for x in rows} == {"leonardo"} and {x["source_id"] for x in rows} == {"src-leonardo"}
    assert leo["leonardo"].jobs and not leo["leonardo"].staged == []
    st = RU.status()
    assert st[r["batch"]]["done"] and st[r["batch"]]["clusters"] == ["leonardo"]
    led = json.loads((P.DATA / "gpu_ledger_leonardo.json").read_text())
    assert sum(v["a100_h"] for v in led.values()) == 1.0 and not P.LEDGER.exists()
    RU.submit(i, cases=["r3-c1"], cluster="ferranti")
    RU.status()
    fer = json.loads((P.DATA / "gpu_ledger_ferranti.json").read_text())
    assert [v["h100_h"] for v in fer.values()] == [0.5]


def test_each_cluster_pumped_within_its_own_caps(labdata, leo, monkeypatch):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    leo["leonardo"].running = BK.cap("leonardo")[1] - 1  # all campaigns: one slot left of the user job cap
    r = RU.submit(i, cases=["r3-c1", "r3-c2", "r3-c3"], cluster="leonardo")
    assert len(r["submitted"]) == 1 and r["still_queued"] == 2
    g = RU.submit(i, cases=["r3-c1"])  # Galvani is independent
    assert len(g["submitted"]) == 1
    leo["leonardo"].running = 0
    assert len(RU.pump()["submitted"]) == 2


def test_route_unsubmitted_and_replan_partial(labdata, leo, galvani):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    galvani.running = 35
    b = RU.submit(i, cases=["r3-c1", "r3-c2", "r3-c3"])["batch"]  # one job on Galvani, two local
    galvani.running = 36
    out = RU.route(b, "leonardo", "Galvani congested")
    new = out["replanned"]
    assert new.endswith("-leo") and out["left_in_slurm"] and out["moved"] == 2
    p = RU.pump()
    assert len(p["submitted"]) == 3 and not RU.queued()
    assert {r["cluster"] for r in RU.registry() if r["batch"] == new} == {"leonardo"}
    st = RU.status()
    assert st[b]["states"].get("WITHDRAWN") == 2
    assert st[b]["done"]  # withdrawn rows do not keep a batch open (the watch would never end)
    c = RU.submit(i, cases=["r3-c4"], dry=False)  # queued (Galvani full) -> plain route, no re-plan
    assert RU.route(c["batch"], "ferranti", "free H100s")["replanned"] is None
    assert len(RU.pump()["submitted"]) == 1
    with pytest.raises(SystemExit, match="reason"):
        RU.route(c["batch"], "leonardo", "")


def _results(batch, vals):
    for k, v in vals.items():
        write_result(P.RAW / batch, k, [[100, v + 0.1], [1100, v]])


def test_score_pairs_only_within_cluster(labdata, leo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(curves, "null_values", lambda name: {})
    monkeypatch.setattr(curves, "null_values_at", lambda name, s: {})
    cases = ["r3-c1", "r3-c2", "r3-c3", "r3-c4", "r3-c5", "r3-c7", "r3-c8"]
    keys = [f"{c}-s1" for c in cases]
    gb = RU.submit("i000", cases=cases)["batch"]
    _results(gb, {k: -0.9 for k in keys})  # Galvani BASE: deep
    lb1 = RU.submit("i000", cases=cases, cluster="leonardo")["batch"]
    lb2 = RU.submit("i000", cases=cases, cluster="leonardo")["batch"]
    _results(lb1, {k: -0.5 + 0.01 * n for n, k in enumerate(keys)})
    _results(lb2, {k: -0.5 - 0.01 * n for n, k in enumerate(keys)})
    i = I.new("x", "h", ["population-racing"], method=BASE)
    mb = RU.submit(i, cases=cases, cluster="leonardo")["batch"]
    _results(mb, {k: -0.6 for k in keys})
    r = S.score(mb)
    assert r["cluster"] == "leonardo" and r["control"] == ["lab BASE batches on leonardo"]
    assert r["d"] == pytest.approx(-0.1)  # vs Leonardo BASE (-0.5), not Galvani's -0.9
    assert r["noise"]["source"].startswith("leonardo null") and not r["noise"].get("transferred")
    gm = RU.submit(i, cases=cases)["batch"]
    _results(gm, {k: -0.6 for k in keys})
    assert S.score(gm)["d"] == pytest.approx(0.3)
    f = RU.submit(i, cases=cases[:1], cluster="ferranti")["batch"]
    _results(f, {keys[0]: -0.6})
    rf = S.score(f)
    assert rf["d"] is None and rf["no_control"] == [keys[0]] and rf["noise"]["transferred"]
    assert S.score(mb, at_s=300)["cluster"] == "leonardo"


def test_score_refuses_mixed_batch(labdata, leo, galvani):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    galvani.running = 35
    b = RU.submit(i, cases=["r3-c1", "r3-c2"])["batch"]
    P.append_jsonl(P.ROUTES, dict(batch=b, cluster="leonardo", reason="t"))  # forced mix (route() re-plans instead)
    RU.pump()
    with pytest.raises(SystemExit, match="spans clusters"):
        S.score(b)
    assert S.score(b, cluster="leonardo")["n_planned"] == 1


def test_auto_balance_moves_whole_batches_to_clusters_with_base(labdata, leo, galvani):  # noqa: F811
    i = I.new("x", "h", ["population-racing"], method=BASE)
    RU.submit("i000", cases=["r3-c1", "r3-c2"], cluster="leonardo")  # Leonardo control for these keys
    galvani.running = 36  # Galvani full
    r = RU.submit(i, cases=["r3-c1", "r3-c2"])
    assert len(r["submitted"]) == 2 and r["still_queued"] == 0
    rows = [x for x in RU.registry() if x["batch"] == r["batch"]]
    assert {x["cluster"] for x in rows} == {"leonardo"}
    assert BK.routes()[r["batch"]] == "leonardo"
    assert any(m.startswith("methods/") for m in leo["leonardo"].staged)  # method staged on the balanced cluster
    c = RU.submit(i, cases=["r3-c3"])  # no BASE for r3-c3 off Galvani: it waits for Galvani
    assert c["still_queued"] == 1 and c["batch"] not in BK.routes()
    b = RU.submit("i000", cases=["r3-c4"])  # BASE batches never move
    assert b["still_queued"] == 2 and b["batch"] not in BK.routes()  # r3-c3 and this BASE wait


def test_confirm_on_cluster_has_its_own_base(labdata, leo, galvani):  # noqa: F811
    from lab.agentkit import confirm as CF
    i = I.new("x", "h", ["population-racing"], method=BASE)
    I.record_result(i, "screen", "b000", dict(d=-0.05, verdict="deeper than BASE beyond noise"))
    out = CF.request(i, "screen d -0.05", cluster="leonardo")
    assert out["base"]["batch"].endswith("-leo") and out["method"]["batch"].endswith("-leo")
    j = I.new("y", "h", ["population-racing"], method=BASE)
    I.record_result(j, "screen", "b000", dict(d=-0.05, verdict="deeper than BASE beyond noise"))
    out = CF.request(j, "screen d -0.05")  # Galvani has no confirm BASE yet: one is queued there
    assert "base" in out and not out["base"]["batch"].endswith("-leo")
    k = I.new("z", "h", ["population-racing"], method=BASE)
    I.record_result(k, "screen", "b000", dict(d=-0.05, verdict="deeper than BASE beyond noise"))
    assert "base" not in CF.request(k, "again", cluster="leonardo")  # shared per cluster


def test_lost_submit_reply_is_reconciled_from_the_ledger(labdata, leo):  # noqa: F811
    f = leo["leonardo"]
    real = f.submit
    led = {}

    def lost(task, *a, **k):  # the controller submitted, but the reply never arrived
        jid, msha = real(task, *a, **k)
        led[task] = dict(job_id=jid, nonce="lab-x", method_sha256=msha)
        raise RuntimeError("timeout")
    f.submit, f.ledger = lost, led.get
    i = I.new("x", "h", ["population-racing"], method=BASE)
    r = RU.submit(i, cases=["r3-c1"], cluster="leonardo")
    rows = RU.registry()
    assert r["submitted"] == [rows[0]["job"]] and rows[0]["reconciled_from_ledger"] == "lab-x"
    f.submit, f.ledger = (lambda *a, **k: (_ for _ in ()).throw(RuntimeError("down"))), (lambda t: None)
    P.append_jsonl(P.QUEUE, dict(rows[0], batch="bX", job=None))
    with pytest.raises(RuntimeError):  # nothing in the ledger: the failure stays visible, nothing is invented
        RU.pump()
