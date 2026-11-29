"""HX4 (lab/hx4): the assembled base equals rep2-long call for call; the frame guards the commit deadline; fresh set 4
is disjoint from everything used before; the paired score and the stop rule."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/hx1"))
sys.path.insert(0, str(ROOT / "lab/hx3"))
sys.path.insert(0, str(ROOT / "lab/hx4"))
import budget as BG  # noqa: E402
import frame  # noqa: E402
import score  # noqa: E402
from sandbox import check  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DIM = 12


def load_code(code, tmp_path, name):
    p = tmp_path / f"{name}.py"
    p.write_text(code)
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def fake_ctx(eval_budget=8000.0, n_lib=150):
    calls = []
    tm = np.array([i % 3 == 0 for i in range(DIM)])
    lb = np.where(tm, -360.0, 0.0)
    ub = np.where(tm, 360.0, 1.0)
    target = np.linspace(-0.8, 0.8, DIM)

    def merit(z, off):
        return np.sum((np.tanh(z) - target) ** 2, axis=1) - 1.0 + off, 2 * (np.tanh(z) - target) / np.cosh(z) ** 2

    def vg(z):
        calls.append(("full", float(np.round(z.sum(), 6))))
        return merit(z, 0.0)

    def lowfi(nf):
        def g(z):
            calls.append((f"low{nf}", float(np.round(z.sum(), 6))))
            return merit(z, 0.01)
        return g
    rng = np.random.default_rng(0)
    lib = [dict(kv=rng.uniform(lb, ub)) for _ in range(n_lib)]
    lib += lib[:20]  # duplicates, as the real library's quarter turns can give
    clock = BG.EvalBudgetClock(0.0, eval_budget, 10.0)
    ctx = BG.Context3(vg, 64, clock, [f"k{i}" for i in range(DIM)], ["tuning" if t else "mass" for t in tm],
                      [None] * DIM, lb, ub, "T", lib, lambda kv, keys, lb, ub: np.asarray(kv), 7, lowfi, None,
                      lowfi_cost={5: 0.1, 10: 0.2, 25: 0.5})
    return ctx, calls


def run(mod, ctx):
    try:
        mod.search(ctx)
    except BG.BudgetExhausted:
        pass
    return ctx.clock.best


def test_assembled_base_equals_rep2_long(tmp_path):
    rep2 = load_code(frame.rep2_code(), tmp_path, "rep2")
    base = load_code(frame.assemble(frame.BASE_EXPLORE), tmp_path, "base")
    c1, calls1 = fake_ctx()
    c2, calls2 = fake_ctx()
    b1, b2 = run(rep2, c1), run(base, c2)
    assert len(calls1) > 300 and calls1 == calls2 and b1 == b2
    assert {k for k, _ in calls1} == {"full", "low10"}


def test_assembled_code_passes_sandbox():
    assert check(frame.assemble(frame.BASE_EXPLORE)) is None
    assert frame.check_explore(frame.BASE_EXPLORE) is None


def test_check_explore_rejects_frame_names():
    assert "search" in frame.check_explore("def explore(ctx, S):\n    pass\ndef search(ctx):\n    pass\n")
    assert "no top-level" in frame.check_explore("def helper():\n    pass\n")
    assert "prepare" in frame.check_explore("def explore(ctx, S):\n    pass\ndef prepare(t):\n    pass\n")


def test_commit_deadline_stops_without_tail(tmp_path):
    late = ("import numpy as np\n\ndef explore(ctx, S):\n    z = ctx.to_z(ctx.transplant_all()[:64])\n"
            "    while True:\n        ctx.eval_z_lowfi(z, 10)\n")
    mod = load_code(frame.assemble(late), tmp_path, "late")
    ctx, calls = fake_ctx()
    run(mod, ctx)
    assert ctx.elapsed() < ctx.budget and ctx.elapsed() >= frame.COMMIT_MAX * ctx.budget * 0.99
    assert not [k for k, _ in calls if k == "full"]
    assert ctx.eval_z.__func__ is BG.Context3.eval_z  # guard removed


def test_frame_pads_and_truncates(tmp_path):
    for n in (10, 200):
        code = (f"import numpy as np\n\ndef explore(ctx, S):\n    z = ctx.to_z(ctx.transplant_all()[:{n}])\n"
                f"    return dict(z=z, bestlow=np.arange({n}, dtype=float))\n")
        ctx, calls = fake_ctx(eval_budget=600.0)
        run(load_code(frame.assemble(code), tmp_path, f"n{n}"), ctx)
        assert calls and calls[0][0] == "full" and ctx.clock.best < 1e9


def test_fresh4_disjoint():
    p = F2 / "data/hx4-20261128/fresh4-cases.json"
    if not p.exists():
        pytest.skip("fresh set 4 not drawn")
    sys.path.insert(0, str(F2))
    import fresh_cases4 as FC
    import s2ft_base as B
    cases = json.loads(p.read_text())["cases"]
    assert len(cases) == 10 and len({c["topology_seed"] for c in cases}) == 10
    orbits = set().union(*(B.own_orbit(c["topology"]) for c in cases))
    lib = {e["topology"] for e in B.load_library(str(F2 / "data/assets/lib-v5.json"))}
    train = {e["topology"] for e in json.loads((F2 / "data/hx1-20261126/train-v1.json").read_text())["entries"]}
    assert not orbits & (lib | train)
    used_seeds, used_topos = FC.used_in_data()
    assert not {c["topology_seed"] for c in cases} & used_seeds
    assert not orbits & used_topos
    chal = {int(l.split()[1]) for r in ("r3", "r4") for l in (F2 / f"{r}cases.txt").read_text().splitlines()}
    earlier = [c for q in FC.EARLIER for c in json.loads(q.read_text())["cases"]]
    assert not {c["topology_seed"] for c in cases} & (chal | {c["topology_seed"] for c in earlier})
    assert not orbits & {c["topology"] for c in earlier}
    dev = json.loads((F2 / "data/hx4-20261128/dev-cases.json").read_text())["cases"]
    assert not {c["topology_seed"] for c in cases} & {c["topology_seed"] for c in dev}


def test_paired_score_and_stop_rule():
    ref = {"a-s1": {"600": -0.5}, "a-s2": {"600": -0.4}, "b-s1": {"600": -0.3}, "b-s2": {"600": None}}
    cand = {"a-s1": {"600": -0.6}, "a-s2": {"600": -0.6}, "b-s1": {"600": -0.2}, "b-s2": {"600": -1.0}}
    p = score.paired(cand, ref)
    assert p["n_pairs"] == 3 and p["dropped_ref"] == ["b-s2"]
    assert p["per_topology"] == pytest.approx({"a": -0.15, "b": 0.1})
    assert p["score"] == pytest.approx(-0.025) and p["deeper"] == 1
    assert score.fails_holdout(p)
    cand["a-s1"] = None
    assert score.paired(cand, ref)["score"] is None
    good = score.paired({f"t{i}-s1": {"600": -1.0 - 0.01 * i} for i in range(8)},
                        {f"t{i}-s1": {"600": -0.5} for i in range(8)})
    assert good["ci"][1] < 0 and not score.fails_holdout(good)


def test_controller_modes():
    import hx4_controller as O

    def rec(r, mode, s):
        return dict(round=r, mode=mode, paired=dict(score=s))
    recs = [rec(1, "normal", -0.01), rec(2, "normal", 0.02)]
    assert O.next_mode(recs) == "normal"
    recs.append(rec(3, "normal", 0.01))
    assert O.next_mode(recs) == "diversify"
    recs.append(rec(4, "diversify", 0.05))
    assert O.next_mode(recs) == "exploit"
    recs.append(rec(5, "exploit", 0.0))
    assert O.next_mode(recs) == "normal"
    recs.append(rec(6, "normal", 0.03))
    assert O.next_mode(recs) == "diversify"
    recs.append(rec(7, "diversify", -0.2))
    assert O.incumbent(recs)["round"] == 7 and O.next_mode(recs) == "normal"


def test_v3_frame_carries_donor_table(tmp_path):
    if not frame.TABLE.exists():
        pytest.skip("donor table not built")
    code = ("import numpy as np\n\ndef explore(ctx, S):\n    assert len(S.donor_diag) == len(ctx.library)\n"
            "    assert S.diag_cols[1] == 'n_hard_at_limit'\n"
            "    return dict(z=ctx.to_z(ctx.transplant_all()[:64]))\n")
    full = frame.assemble(code, with_table=True)
    assert check(full) is None and "HX4_DIAG = {}" not in full
    tab = json.loads(frame.TABLE.read_text())["rows"]
    key = next(iter(tab))
    topo, loss = key.split("|")
    ctx, _ = fake_ctx(eval_budget=300.0)
    ctx.library[0] = dict(topology=topo, loss=float(loss), kv=ctx.library[0]["kv"])
    mod = load_code(full, tmp_path, "v3")
    run(mod, ctx)  # explore's asserts ran; the lookup itself is checked below
    S = mod.HX4Setup(ctx, 0.0, 100.0, lambda: 0.1)
    assert S.donor_diag[0] == tab[key] and S.donor_diag[1] is None


def test_v3_brief_and_modes():
    import brief_v3
    t = brief_v3.task_text("x")
    assert "FAMILY gap" in t and "S.donor_diag" in t and "## The frozen frame" in t
    assert "{" not in brief_v3.MODES["normal"].format(r=3, code="")[:5]
