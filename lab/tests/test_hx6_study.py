"""HX6 arm setup, quota and the arm CLIs' study guards (no network, no git, no cluster)."""
import json
import shutil

import pytest

from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import runs as RU
from lab.hx6 import armcli as AC
from lab.hx6 import briefs as BR
from lab.hx6 import plain as PL
from lab.hx6 import quota as Q
from lab.hx6 import setup_arm as SA
from lab.hx6 import study as S
from lab.tests.agentkit_fixtures import galvani, labdata, write_result  # noqa: F401


def _open(ns, rnd, t="2026-11-30T10:00:00Z"):
    S.append_jsonl(S.control(ns) / "rounds.jsonl", dict(ev="open", round=rnd, t=t, files={}))


def _q(ns, batch, key, budget=1200, t="2026-11-30T10:05:00Z"):
    S.append_jsonl(ns / "queue.jsonl", dict(batch=batch, key=key, budget=budget, queued_utc=t, idea="i001"))


def test_quota_counts_round_rows_and_refuses(tmp_path):
    ns = tmp_path / "hx6-lab"
    with pytest.raises(SystemExit, match="no round is open"):
        Q.check(ns, 1, 1200)
    _open(ns, 1)
    for k in range(10):
        _q(ns, "hx6A1.b001-i001-screen", f"k{k}")
    _q(ns, "seed-b012-i000-screen-leo", "x", t="2026-11-30T11:00:00Z")  # seeded rows never count
    _q(ns, "hx6A1.b002-i001-screen", "s1", budget=120)
    assert Q.used(ns, 1) == dict(screen=10, smoke=1)
    assert Q.check(ns, 2, 1200) == 1
    with pytest.raises(SystemExit, match="2 runs left"):
        Q.check(ns, 3, 1200)
    with pytest.raises(SystemExit, match="not allowed"):
        Q.check(ns, 1, 600)
    S.append_jsonl(S.control(ns) / "rounds.jsonl", dict(ev="close", round=1, t="2026-11-30T12:00:00Z"))
    assert Q.current(ns) is None and Q.last_closed(ns) == 1
    _open(ns, 2, "2026-11-30T13:00:00Z")
    assert Q.used(ns, 2) == dict(screen=0, smoke=0) and "round 2 open" in Q.text(ns)


def test_words_strip_global_options():
    assert AC.words(["--author", "x y", "run", "--json", "submit", "i001"])[:2] == ["run", "submit"]
    assert AC.blocked(["--author=z", "confirm", "i001"], S.CFG["blocked_full"])
    assert AC.blocked(["atlas", "build"], S.CFG["blocked_full"]) and not AC.blocked(["atlas", "query", "basins"],
                                                                                   S.CFG["blocked_full"])


def test_guard_submit(tmp_path, labdata):  # noqa: F811
    ns = tmp_path / "hx6-lab"
    _open(ns, 1)
    a = S.arm("A1")
    out = AC.guard_submit(a, ns, ["run", "submit", "i001", "--cases", "r3-c1,r3-c2"])
    assert out[-2:] == ["--cluster", "leonardo"]
    for bad, why in ((["--stage", "r4"], "screen stage"), (["--cluster", "galvani"], "leonardo only"),
                     (["--recorder", "on"], "recorder"), (["--seeds", "1,2"], "seeds"), (["--budget", "600"],
                                                                                         "not allowed")):
        with pytest.raises(SystemExit, match=why):
            AC.guard_submit(a, ns, ["run", "submit", "i001", *bad])
    with pytest.raises(SystemExit, match="quota"):
        AC.guard_submit(a, ns, ["run", "submit", "i001", "--budget", "120"])  # 12 smoke runs > 4
    assert AC.guard_submit(a, ns, ["run", "submit", "i001", "--budget", "120", "--dry-run"])  # dry runs are free


def test_batch_prefix_keeps_namespaces_apart(labdata, galvani, monkeypatch):  # noqa: F811
    monkeypatch.setattr(P, "BATCH_PREFIX", "hx6B1.")
    i = I.new("x", "h", ["population-racing"], method=P.BASE_METHOD)
    assert RU.submit(i, cases=["r3-c1"])["batch"] == "hx6B1.b001-i001-screen"
    assert galvani.jobs[next(iter(galvani.jobs))]["batch"] == "hx6B1.b001-i001-screen"


def _fake_worktree(tmp_path):
    wt = tmp_path / "wt"
    src = wt / SA.DATA_REL
    shutil.copytree(S.ROOT / "lab/hx6", wt / "lab/hx6")
    (wt / "lab/agentkit").mkdir(parents=True)
    shutil.copy2(S.ROOT / "lab/agentkit/project.json", wt / "lab/agentkit/project.json")
    for f in ("review.py", "score.py", "basins.py"):
        (wt / "lab/agentkit" / f).write_text("# microscope\n")
    (wt / "lab/atlas").mkdir(parents=True)
    (wt / ".claude/skills/l2d-research").mkdir(parents=True)
    (wt / ".claude/skills/l2d-research/SKILL.md").write_text("full skill")
    (wt / "docs/research").mkdir(parents=True)
    (wt / "docs/research/2026-11-30-hx6-protocol.md").write_text("protocol")
    (src / "raw" / "b012-i000-screen-leo" / "r3-c1-s1").mkdir(parents=True)
    (src / "raw" / "b014-i000-screen-leo").mkdir(parents=True)
    (src / "atlas").mkdir()
    (src / "atlas" / "atlas.sqlite").write_bytes(b"db")
    (src / "leonardo-source-identity.json").write_text("{}")
    for b in ("b012-i000-screen-leo", "b014-i000-screen-leo", "b013-i021-screen-leo"):
        for f in ("queue.jsonl", "runs.jsonl"):
            S.append_jsonl(src / f, dict(batch=b, key="r3-c1-s1", idea=b.split("-")[1], job="1", budget=1200,
                                         queued_utc="2026-11-29T00:00:00Z", cluster="leonardo"))
    return wt


@pytest.mark.parametrize("arm", ["B1", "C1"])
def test_setup_arm(tmp_path, arm):
    wt = _fake_worktree(tmp_path)
    man = SA.setup(arm, commit="abc", git=False, wt=wt, atlas_src=wt / SA.DATA_REL / "atlas")
    ns = S.namespace(arm, wt)
    cfg = json.loads((S.control(ns) / "project.json").read_text())
    assert cfg["batch_prefix"] == f"hx6{arm}." and cfg["clusters"]["leonardo"]["lab_max_inflight"] == S.ARMS[arm]["cap"]
    assert cfg["galvani"]["lab_max_inflight"] == 0 and cfg["clusters"]["ferranti"]["lab_max_inflight"] == 0
    assert man["seeded"] == ["seed-b012-i000-screen-leo", "seed-b014-i000-screen-leo"]
    assert {r["batch"] for r in S.read_jsonl(ns / "runs.jsonl")} == set(man["seeded"])
    assert (ns / "raw/seed-b012-i000-screen-leo/r3-c1-s1").is_dir() and (ns / "leonardo-source-identity.json").exists()
    assert not (wt / "docs/research/2026-11-30-hx6-protocol.md").exists() and not (wt / "lab/hx6/probes.json").exists()
    assert (wt / "lab/hx6/armcli.py").exists() and (wt / "lab/hx6/plain.py").exists()
    own = json.loads((wt / "lab/hx6/study.json").read_text())
    assert list(own["arms"]) == [arm] and "all_remove" not in own
    lab = (wt / "bin/lab").read_text()
    assert f"HX6_ARM={arm}" in lab and "lab.hx6.armcli" in lab
    st = json.loads((wt / ".claude/settings.local.json").read_text())
    assert st["model"] == S.CFG["model"] and st["env"]["LAB_DATA"] == f"{wt}/hx6-lab"
    assert f"Read(/{S.ROOT}/**)" in st["permissions"]["deny"] and "Bash(git:*)" in st["permissions"]["deny"]
    assert any(str(S.worktree("A1")) in d for d in st["permissions"]["deny"])
    brief = (wt / "HX6-BRIEF.md").read_text()
    assert "leonardo" in brief and "12 screen runs at 1200 s" in brief
    if arm == "C1":
        assert not (wt / "lab/agentkit/score.py").exists() and not (wt / "lab/atlas").exists()
        assert "lab result" in (wt / ".claude/skills/l2d-research/SKILL.md").read_text()
        assert "lab basins" not in brief and not (ns / "atlas").exists()
    else:
        assert (wt / "lab/agentkit/score.py").exists() and (ns / "atlas/atlas.sqlite").exists()
        assert "lab basins" in brief
        assert f"Edit(/{wt}/HX6-BRIEF.md)" in st["permissions"]["deny"]


def test_round_messages_differ_only_in_memory():
    assert "Read HX6-BRIEF.md" in BR.round_message("A1", 3) and "lab idea tree" in BR.round_message("A1", 3)
    assert "next round is open" in BR.round_message("B1", 3)
    assert "nominate" in BR.round_message("C1", S.CFG["rounds"])
    assert "self-edit" in BR.brief("Bp1") and "self-edit" not in BR.brief("B1")


def test_plain_refuses_microscope_and_reports_raw(labdata, tmp_path):  # noqa: F811
    a = S.arm("C1")
    with pytest.raises(SystemExit, match="plain arm"):
        PL.main(["score", "b001"], a, tmp_path)
    with pytest.raises(SystemExit, match="plain arm"):
        PL.main(["basins", "b001"], a, tmp_path)
    for b, idea, v in (("seed-b012-i000-screen-leo", "i000", -0.30), ("hx6C1.b003-i001-screen-leo", "i001", -0.45)):
        for key in ("r3-c1-s1", "r3-c2-s1"):
            row = dict(batch=b, idea=idea, key=key, budget=1200, stage="screen", job="7", cluster="leonardo",
                       queued_utc="t")
            P.append_jsonl(P.QUEUE, row)
            P.append_jsonl(P.RUNS, row)
            write_result(P.RAW / b, key, [(10.0, 0.5), (200.0, v), (1000.0, v - 0.1)])
    r = PL.result("hx6C1.b003-i001-screen-leo")
    assert r["horizons"][300]["mean_method_minus_base"] == pytest.approx(-0.15)
    assert r["horizons"][1200]["n_pairs"] == 2
    txt = PL.text(r)
    assert "BASE -0.300" in txt and "CI" not in txt and "noise" not in txt
