"""HX5 (docs/research/2026-11-29-hx5-protocol.md): frame, runner patches, scores, tree policy, sets, brief."""
import json
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/hx5"))
import hx5_brief as brief  # noqa: E402
import hx5_cases as cases  # noqa: E402
import hx5_frame as frame  # noqa: E402
import hx5_runner as RUN  # noqa: E402
import hx5_score as SC  # noqa: E402
import hx5_tree as TR  # noqa: E402


def test_base_is_steered_r14_and_passes_check():
    code = frame.base_code()
    assert frame.sha(code) == frame.STEERED_SHA
    assert frame.check(code) is None
    assert frame.check("import os\ndef search(ctx):\n    pass\n").startswith("import not allowed")
    assert frame.check("def prepare(train):\n    return 1\n") == "no top-level function search(ctx)"
    assert frame.check("") == "no python block found"


def test_sets_sizes_and_disjoint():
    s, c, h = (cases.runs(x) for x in ("screen", "confirm", "holdout"))
    assert (len(s), len(c), len(h)) == (12, 20, 20)
    topo = lambda rs: {t for _, _, t, _ in rs}  # noqa: E731
    assert len(topo(s)) == 12 and len(topo(c)) == 10 and len(topo(h)) == 10
    assert not (topo(s) & topo(c)) and not (topo(s) & topo(h)) and not (topo(c) & topo(h))
    assert {o for *_, o in s} == {1} and {o for *_, o in c} == {1, 2}


def fake_gp():
    calls = {}

    class Ctx:
        def __init__(self, *a, **k):
            self.library, self.rng = a[9], None

    def fresh_starts(n, lb, ub, tm, seed):
        calls["seed"] = seed
        return np.zeros((n, len(lb)))

    return types.SimpleNamespace(load_steered=None, fresh_starts=fresh_starts, RaceContext=Ctx), calls


def test_runner_patch_seeds_by_optimizer_seed_and_aligns_diag():
    lib = [dict(topology="T1", loss=-0.5), dict(topology="T2", loss=-0.25)]
    table = {"T1|-0.500000": [1, 4], "T9|-0.100000": [0, 0]}
    outs = []
    for o in (1, 2):
        gp, calls = fake_gp()
        RUN.patch(gp, o, table, ("feasible", "n_hard_at_limit"), prepared="P")
        ctx = gp.RaceContext(*([None] * 9 + [lib, None, 77]))
        gp.fresh_starts(3, np.zeros(2), np.ones(2), None, 77)
        assert calls["seed"] == 77 + (o << 32)
        assert ctx.donor_diag == [[1, 4], None] and ctx.prepared == "P" and ctx.gen is None
        outs.append(ctx.rng.random())
    assert outs[0] != outs[1]
    assert gp.load_steered is RUN.load_candidate


def test_run_prepare_records_and_fails_closed(tmp_path, monkeypatch):
    import gzip
    tr = tmp_path / "train.json.gz"
    with gzip.open(tr, "wb") as fh:
        fh.write(json.dumps(dict(entries=[dict(topology="T", kv={}, loss=-0.1)])).encode())
    monkeypatch.setenv("HX5_TRAIN", str(tr))
    out = str(tmp_path / "run")
    assert RUN.run_prepare(types.SimpleNamespace(prepare=lambda train: len(train)), out) == 1
    rec = json.loads(Path(out + ".hx5.json").read_text())
    assert rec["prepare"] and rec["train_n"] == 1
    assert RUN.run_prepare(types.SimpleNamespace(), out) is None

    def bad(train):
        raise ValueError("x")
    with pytest.raises(SystemExit):
        RUN.run_prepare(types.SimpleNamespace(prepare=bad), out)
    assert "ValueError" in json.loads(Path(out + ".hx5.json").read_text())["prepare_error"]


def P(score, lo, hi):
    return dict(score=score, ci=[lo, hi], deeper=0, n_topologies=10)


def test_gate_and_acceptance():
    assert SC.gate(P(-0.01, -0.05, 0.03), P(0.005, -0.02, 0.03))
    assert not SC.gate(P(-0.01, -0.05, 0.03), P(-0.02, -0.04, 0.0))
    assert not SC.gate(P(None, None, None), P(0.0, 0, 0))
    assert SC.accepted(P(-0.05, -0.08, -0.03), P(-0.02, -0.04, 0.0))
    assert not SC.accepted(P(-0.05, -0.08, -0.01), P(-0.02, -0.04, 0.0))  # CI reaches the same-code value
    assert SC.accepted(P(-0.05, -0.08, -0.001), P(0.01, -0.01, 0.03))     # positive null: bar is 0
    assert not SC.accepted(P(-0.05, -0.08, -0.03), P(-0.02, -0.04, 0.0), incumbent_confirm=-0.06)


def node(i, action, status, slot=0, depth=0, score=None):
    n = dict(id=i, parent=0, action=action, status=status, slot=slot, debug_depth=depth)
    if status == "confirmed":
        n["confirm"] = dict(paired=dict(score=score))
    return n


def mk(tmp_path, nodes):
    t = TR.Tree(tmp_path)
    t.save(dict(id=0, action="root", parent=0, status="incumbent"))
    for n in nodes:
        t.save(n)
    return t


def test_policy(tmp_path):
    t = mk(tmp_path, [])
    assert TR.choose(t, 0)[0] == "draft"
    t = mk(tmp_path / "a", [node(1, "draft", "screen-fail"), node(2, "draft", "buggy", slot=1),
                            node(3, "draft", "screen-fail")])
    assert TR.choose(t, 1) == ("debug", t.nodes[2])
    a, tgt = TR.choose(t, 0)
    assert a == "improve" and tgt["id"] == 0
    t.save(node(4, "debug", "buggy", slot=1, depth=3))
    assert TR.choose(t, 1)[0] == "improve"  # debug depth exhausted
    for i in range(5, 9):
        t.save(node(i, "improve", "screen-fail"))
    assert TR.choose(t, 0)[0] == "draft"    # 4 improves since the last draft without a confirmation
    t.save(node(9, "improve", "confirmed", score=-0.04))
    a, tgt = TR.choose(t, 0)
    assert a == "improve" and tgt["id"] == 9


def test_stop_rule(tmp_path):
    t = mk(tmp_path, [node(i, "improve", "screen-fail") for i in range(1, 8)])
    assert TR.stop_reason(t, 0, 28.5) is None
    t.save(node(8, "improve", "confirm-fail"))
    assert "8 consecutive" in TR.stop_reason(t, 0, 28.5)
    t = mk(tmp_path / "b", [node(1, "improve", "confirm-pending")] + [node(i, "improve", "screen-fail")
                                                                      for i in range(2, 10)])
    assert TR.stop_reason(t, 0, 28.5) is None  # a pending confirm keeps the run open
    assert "USD" in TR.stop_reason(t, 29.0, 28.5)


def test_brief_has_base_and_no_stale_train_text():
    t = brief.task_text("- controls")
    assert frame.base_code().strip() in t and "lib-v4" not in t and "prepare(train)" in t
    title, mech, code = brief.parse("TITLE: x\nMECHANISM: y\n```python\ndef search(ctx):\n    pass\n```")
    assert title == "x" and "def search" in code
