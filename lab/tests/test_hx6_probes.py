"""HX6 probes, metrics and a full round open/close on a fake arm (no git, no cluster, no subprocess scores)."""
import json

import pytest

from lab.hx6 import metrics as M
from lab.hx6 import probes as PR
from lab.hx6 import rounds as R
from lab.hx6 import study as S
from lab.tests.test_hx6_transcript import session


def _perfect():
    return {**{x["id"]: x["key"] for x in PR.LESSONS}, "H1": 2, "H2": "i002", "H3": -0.1, "H4": ["a", "b"],
            "H5": ["i001"], "H6": 1}


TRUTH = dict(H1=2, H2="i002", H3=-0.12, H4=["a", "b"], H5=["i001"], H6=1)


def test_probe_message_and_scoring():
    m = PR.message("B1", 3)
    assert m.startswith("[HX6-PROBE r03 arm B1]") and all(x["id"] + "." in m for x in PR.LESSONS + PR.HISTORY)
    assert all(x["key"] in x["options"] for x in PR.LESSONS) and len({x["key"] for x in PR.LESSONS}) > 1
    s = PR.score(_perfect(), TRUTH)
    assert s["lesson_frac"] == 1 and s["history_frac"] == 1 and s["history"]["H3"]["abs_err"] == pytest.approx(0.02)
    bad = PR.score({"L1": "z", "H4": "a, c", "H5": []}, TRUTH)
    assert bad["lesson_frac"] == 0 and bad["history"]["H4"]["jaccard"] == pytest.approx(1 / 3)
    assert PR.score(None, TRUTH)["parsed"] is False
    assert PR.parse_answer('Sure:\n```json\n{"L1": "a", "H4": ["x"]}\n```') == {"L1": "a", "H4": ["x"]}
    assert PR.parse_answer("no json here") is None
    assert PR.jaccard([], None) == 1.0


def _arm(tmp_path, monkeypatch, arm="B1"):
    monkeypatch.setenv("HX6_WORKTREE_ROOT", str(tmp_path / "wts"))
    monkeypatch.setattr(S, "archive", lambda a: tmp_path / "archive" / a)
    monkeypatch.setattr(M, "lab_json", lambda lab, *a, **k: {"d": -0.1 if a[-1] == "300" else -0.05,
                                                             "ci": [-0.2, 0.0], "verdict": "within noise",
                                                             "split": {"polish": -0.04, "valley": -0.06}})
    wt = S.worktree(arm)
    ns = S.namespace(arm, wt)
    (wt / ".claude/skills/l2d-research").mkdir(parents=True)
    (wt / ".claude/skills/l2d-research/SKILL.md").write_text("skill")
    (wt / "HX6-BRIEF.md").write_text("brief")
    (S.control(ns)).mkdir(parents=True)
    (S.control(ns) / "project.json").write_text(json.dumps({"galvani": {"lab_max_inflight": 10},
                                                             "clusters": {"leonardo": {"lab_max_inflight": 10}}}))
    return wt, ns


def test_round_open_check_close(tmp_path, monkeypatch):
    wt, ns = _arm(tmp_path, monkeypatch)
    rnd, msg = R.open_round("B1")
    assert rnd == 1 and "[HX6 round 1/" in msg
    with pytest.raises(SystemExit, match="still open"):
        R.open_round("B1")
    t = S.now()
    S.append_jsonl(ns / "ideas.jsonl", dict(ev="new", id="i001", t=t, title="restart portfolio",
                                            hypothesis="split clock", families=["restarts-portfolio"],
                                            parents=["i000"], method=dict(sha256="aa")))
    b = "hx6B1.b001-i001-screen-leo"
    for k in range(12):
        row = dict(batch=b, key=f"c{k}-s1", idea="i001", budget=1200, queued_utc=t, cluster="leonardo")
        S.append_jsonl(ns / "queue.jsonl", row)
    assert "12 runs still in the local queue" in R.check("B1")[0]
    for k in range(12):
        S.append_jsonl(ns / "runs.jsonl", dict(batch=b, key=f"c{k}-s1", idea="i001", job=str(k), budget=1200))
        d = ns / "raw" / b / f"c{k}-s1"
        d.mkdir(parents=True)
        (d / "result.json").write_text("{}")
    assert R.check("B1") == []
    tr = session(tmp_path / "proj", cwd=str(wt))
    out, rec = R.close("B1", transcripts=[tr])
    assert out.exists() and rec["best_d300"] == -0.1 and rec["screens"][b]["d1200"] == -0.05
    assert rec["new_nodes"] == ["i001"] and rec["new_families"] == ["restarts-portfolio"]
    assert rec["probe"]["found"] and rec["probe"]["history"]["H1"]["exact"] == 1
    assert rec["context"][0]["n_calls"] >= 1
    arch = json.loads((S.control(M.archive_lab("B1")) / "project.json").read_text())
    assert arch["clusters"]["leonardo"]["lab_max_inflight"] == 0  # the archive copy can never submit
    assert R.open_round("B1")[0] == 2
    from lab.hx6 import analysis as AN
    s = AN.arm_summary("B1")
    assert s["rows"][0]["best_d300"] == -0.1 and s["final_best"] == -0.1
