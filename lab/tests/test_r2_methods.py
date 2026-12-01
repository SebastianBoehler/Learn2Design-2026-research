"""R2 search methods (lab/r2): sandbox-clean, run to the budget on a fake context, use both fidelities in the
hand-over frame, and niche's clearing keeps k distinct indices with spread lock patterns."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/hx1"))
sys.path.insert(0, str(ROOT / "lab/hx3"))
sys.path.insert(0, str(ROOT / "lab/hx4"))
import budget as BG  # noqa: E402
from sandbox import check  # noqa: E402

R2 = ROOT / "lab/r2"
METHODS = ["ffhand", "ffhead", "niche", "wide", "inpaint", "inpaintb", "nicheb", "ffhead2", "trendrace", "longrung", "b10x", "b10xwide", "split", "splitearly", "knnb", "resb"]
DIM = 12


def load(name):
    spec = importlib.util.spec_from_file_location(f"r2_{name}", R2 / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def fake_ctx(eval_budget=20000.0, n_lib=1500):
    calls = []
    tm = np.array([i % 3 == 0 for i in range(DIM)])
    lb = np.where(tm, -360.0, 0.0)
    ub = np.where(tm, 360.0, 1.0)
    target = np.linspace(-0.8, 0.8, DIM)

    def merit(z, off):
        return np.sum((np.tanh(z) - target) ** 2, axis=1) - 1.0 + off, 2 * (np.tanh(z) - target) / np.cosh(z) ** 2

    def vg(z):
        calls.append("full")
        return merit(z, 0.0)

    def lowfi(nf):
        def g(z):
            calls.append(f"low{nf}")
            return merit(z, 0.01)
        return g
    rng = np.random.default_rng(0)
    lib = [dict(kv=rng.uniform(lb, ub)) for _ in range(n_lib)]
    clock = BG.EvalBudgetClock(0.0, eval_budget, 10.0)
    ctx = BG.Context3(vg, 64, clock, [f"k{i}" for i in range(DIM)], ["tuning" if t else "mass" for t in tm],
                      [None] * DIM, lb, ub, "T", lib, lambda kv, keys, lb, ub: np.asarray(kv), 7, lowfi, None,
                      lowfi_cost={5: 0.1, 10: 0.2, 25: 0.5})
    return ctx, calls


@pytest.mark.parametrize("name", METHODS)
def test_sandbox_clean(name):
    assert check((R2 / f"{name}.py").read_text()) is None


@pytest.mark.parametrize("name", METHODS)
def test_runs_to_budget_with_both_fidelities(name):
    ctx, calls = fake_ctx(eval_budget=60000.0 if name == "longrung" else 20000.0)  # 100-step rung needs room
    try:
        load(name).search(ctx)
    except BG.BudgetExhausted:
        pass
    assert np.isfinite(ctx.clock.best)
    if name not in ("inpaintb", "nicheb", "trendrace", "longrung", "b10x", "b10xwide", "split", "splitearly", "knnb", "resb"):  # BASE frame starts with the low-fi race
        assert calls[0] == "full"  # full fidelity from the first call
    assert {"full", "low10"} <= set(calls)


def test_clear_keeps_distinct_patterns():
    m = load("niche")
    rng = np.random.default_rng(1)
    tm = np.array([True] * 8 + [False] * 4)
    base = rng.choice([-6.0, 6.0], size=(4, 8))  # four routing patterns
    z = np.concatenate([np.repeat(base, 25, 0), rng.normal(size=(100, 4))], 1)
    score = rng.normal(size=100)
    score[:25] -= 5.0  # pattern 0 dominates the loss order
    idx = m.clear(z, score, 16, tm)
    assert len(idx) == 16 and len(set(idx.tolist())) == 16
    pats = {tuple(np.sign(z[i, :8])) for i in idx}
    assert len(pats) == 4  # top-16 by loss would be pattern 0 only


def load_lowband():
    spec = importlib.util.spec_from_file_location("r2_lowband", R2 / "lowband_runner.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_lowband_method_changes_only_the_race_grid():
    lb = load_lowband()
    for n in lb.GRIDS:
        code = lb.method_code(n)
        assert code.replace(f"    FID = {n}  # lowband_runner grid\n", "    FID = 10\n") == lb.BASE_CODE
        nx = lb.method_code(n, True)
        assert "while False:  # lowband_runner --lb-noextra" in nx and lb.EXTRA not in nx
    assert lb.method_code(10) == lb.BASE_CODE
    assert lb.pop_grid(["--a", "1", "--lb-grid", "9", "--b"]) == (9, False, ["--a", "1", "--b"])
    assert lb.pop_grid(["--lb-grid", "6", "--lb-noextra", "--b"]) == (6, True, ["--b"])
    assert lb.GRIDS[6].max() == pytest.approx(108.0) and lb.GRIDS[10] is None and (lb.GRIDS[9] <= 108.01).sum() == 5


def test_lowband_grid_reaches_the_target_and_leaves_50_alone():
    pytest.importorskip("dfbench")
    from dfbench.problems.base_problem import OpticalSetupProblem
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    lb = load_lowband()
    orig = OpticalSetupProblem.__init__
    try:
        lb.patch_problem({6: lb.GRIDS[6]})
        p6 = UIFOProblem(size=3, topology_seed=687369548, n_frequencies=6)
        p50 = UIFOProblem(size=3, topology_seed=687369548, n_frequencies=50)
    finally:
        OpticalSetupProblem.__init__ = orig
    assert np.allclose(np.asarray(p6._frequencies), lb.GRIDS[6])
    assert np.asarray(p6._target_sensitivities).shape[-1] == 6
    assert np.asarray(p50._frequencies).max() == pytest.approx(5000.0)


def test_inpaint_takes_mismatched_keys_from_matching_donors():
    import json
    m = load("inpaint")
    lib = json.loads((ROOT / ".journal/day-review-20261011/fused2/assets/lib-v5.json").read_text())
    lib = lib["entries"] if isinstance(lib, dict) else lib
    lib = lib[:200]
    target = lib[0]["topology"]
    keys = sorted(lib[0]["kv"])
    assert m.positions("'m01_mt11'|'length'") == (m.SLOT["11"], m.SLOT["01"]) or \
        set(m.positions("'m01_mt11'|'length'")) == {m.SLOT["11"], m.SLOT["01"]}
    assert m.positions("'center21sus'|'mass'") == (m.SLOT["21"],)
    X = np.array([[e["kv"].get(k, np.nan) for k in keys] for e in lib[1:]])
    lib_idx = np.arange(1, len(lib))
    donors = [m.letters(e["topology"]) for e in lib]
    order = list(range(len(X)))
    has = lambda e, k: keys[k] in lib[e]["kv"]
    Xi, changed = m.inpaint(X, order, lib_idx, donors, keys, target, has, 16)
    assert Xi.shape == (16, len(keys)) and sum(changed) > 0
    tl = m.letters(target)
    for r in range(16):
        d = donors[lib_idx[r]]
        for k, key in enumerate(keys):
            ps = m.positions(key)
            if not ps or all(d[p] == tl[p] for p in ps):
                assert Xi[r, k] == X[r, k] or (np.isnan(Xi[r, k]) and np.isnan(X[r, k]))
            elif Xi[r, k] != X[r, k] and np.isfinite(Xi[r, k]):
                src = [j for j in order if X[j, k] == Xi[r, k]]
                assert any(all(donors[lib_idx[j]][p] == tl[p] for p in ps) for j in src)


def test_trendrace_prefers_steep_descent():
    m = load("trendrace")
    steps = 50
    flat = np.full(steps, -0.30)  # plateaued at -0.30
    steep = np.linspace(0.20, -0.25, steps)  # still falling fast, best -0.25
    hist = [np.array([a, b]) for a, b in zip(flat, steep)]
    best = np.array([flat.min(), steep.min()])
    score = m.projected(best, hist)
    assert np.argmin(best) == 0 and np.argmin(score) == 1
    assert np.all(score <= best)


def load_refine():
    spec = importlib.util.spec_from_file_location("r2_refine", R2 / "refine_runner.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_refine_halve_restarts_worst_rows_from_leader():
    m = load_refine()
    import hashlib
    assert hashlib.sha256(m.BASE_CODE.encode()).hexdigest() == m.BASE_SHA
    assert m.pop_flags(["--a", "--halve-at", "0.6", "--halve-k", "1", "--b"]) == (0.6, 1, ["--a", "--b"])
    assert m.pop_flags(["--x"]) == (0.60, 2, ["--x"])
    with pytest.raises(SystemExit):
        m.pop_flags(["--halve-at", "0.8"])
    R, n = 8, 3
    z = np.arange(R * n, dtype=float).reshape(R, n)
    best = np.array([-0.5, -0.7, -0.4, -0.6, np.inf, np.inf, np.inf, np.inf])  # 4 live lineages + 4 pad rows
    best_z = z + 100.0
    live = np.array([True] * 4 + [False] * 4)
    state = (z, np.ones_like(z), np.ones_like(z), best, best_z, np.zeros(R, bool))
    (z2, m2, v2, b2, bz2, d2), moved = m.halve(state, live, lambda c: np.zeros((c, n)), 2)
    assert sorted(moved) == [0, 2]  # the two worst live rows
    assert np.allclose(z2[[0, 2]], best_z[1]) and np.all(m2[[0, 2]] == 0) and np.all(v2[[0, 2]] == 0)
    assert np.all(b2[[0, 2]] == -0.7) and np.allclose(z2[[1, 3]], z[[1, 3]]) and np.all(m2[[1, 3]] == 1)
    assert np.allclose(z2[4:], z[4:])  # pad rows untouched
    _, moved1 = m.halve(state, np.array([True] + [False] * 7), lambda c: np.zeros((c, n)), 2)
    assert moved1 == []


def test_lowband_rung_flag():
    lb = load_lowband()
    assert lb.pop_rung(["--a", "--lb-rung", "25", "--b"]) == (25, ["--a", "--b"])
    assert lb.pop_rung(["--a"]) == (50, ["--a"])
    code = lb.method_code(10, True, 25)
    assert "race(pool, 25, FID, True, 0.1)" in code and "race(pool, 50, FID, True, 0.1)" not in code
    assert lb.method_code(10, True, 50) == lb.method_code(10, True)
    import sys
    sys.path.insert(0, str(ROOT / "lab/hx1"))
    assert check(lb.method_code(6, True, 25)) is None


def load_valley():
    spec = importlib.util.spec_from_file_location("r2_valley", R2 / "valley_runner.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_valley_order_prefers_distinct_valleys_then_fills():
    m = load_valley()
    import hashlib
    assert hashlib.sha256(m.BASE_CODE.encode()).hexdigest() == m.BASE_SHA
    assert m.pop_flags(["--valley-u", "0.4", "--x"]) == (0.4, ["--x"]) and m.pop_flags(["--x"]) == (0.45, ["--x"])
    dim = 50
    a, b = np.full(dim, -3.0), np.full(dim, 3.0)  # two valleys, u about 0.05 and 0.95 (RMS distance about 0.9)
    near = lambda c, e: c + e  # noqa: E731
    z = np.stack([near(a, 0.0), near(a, 0.8), near(a, 1.6), near(b, 0.0), near(a, 2.4), near(b, 0.3)])
    merits = np.array([-0.9, -0.8, -0.7, -0.6, -0.5, 0.2])
    rows = m.valley_order(merits, z, 4, 0.45)
    assert rows[:2] == [0, 3]  # best of valley a, then best of valley b (skipping a's near-duplicates)
    assert rows[2:] == [1, 2]  # then filled by merit
    assert 5 not in m.valley_order(merits, z, 6, 0.45, locked_only=True)  # merit >= 0 is never committed


def test_valley_install_patches_ct1(monkeypatch):
    m = load_valley()
    for p in (ROOT / "lab/ct1", ROOT / ".journal/day-review-20261011/fused2", ROOT / "lab/hx1"):
        monkeypatch.syspath_prepend(str(p))
    algo = pytest.importorskip("algo")
    import global_phase
    monkeypatch.setattr(algo, "commit_rows", algo.commit_rows)
    monkeypatch.setattr(global_phase.Tracker, "pick", global_phase.Tracker.pick)
    m.install(0.45)
    best = np.array([-0.9, -0.8, -0.6, 0.1])
    z = np.stack([np.full(20, -3.0), np.full(20, -2.9), np.full(20, 3.0), np.zeros(20)])
    assert algo.commit_rows(best, z, 2, 0.05) == [0, 2]
    t = global_phase.Tracker(n_track=4)
    t.see_call(z, best)
    zz, mm, info = t.pick(k=3)
    assert list(mm) == [-0.9, -0.6, 0.1] and info["n_distinct"] == 3


def test_splitlb_and_ffanneal_copies():
    import ast
    import hashlib
    spec = importlib.util.spec_from_file_location("r2_splitlb", R2 / "splitlb_runner.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert hashlib.sha256(m.BASE_CODE.encode()).hexdigest() == m.BASE_SHA
    assert m.BASE_CODE == (R2 / "split.py").read_text()
    code = m.method_code(6, False, 25)
    assert check(code) is None and "FID = 6" in code and "race(pool, 25, FID" in code and "split: early" in code
    ast.parse((R2 / "hx6_ffanneal_runner.py").read_text())
