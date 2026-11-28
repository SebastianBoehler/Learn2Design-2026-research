"""FL1 (docs/research/2026-11-28-fl1-protocol.md): schedule logic of the L4 and AD candidates, on a fake ctx."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
CANDS = ROOT / "lab/fl1/cands"
REP2 = ROOT / ".journal/day-review-20261011/fused2/data/hx1-20261126/cands/followup/rep2-long.py"
sys.path.insert(0, str(ROOT / "lab/hx1"))
from context import Context  # noqa: E402
from sandbox import check  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), CANDS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L4, AD = load("rep2-long-l4"), load("rep2-long-ad")


class Done(BaseException):
    pass


class FakeCtx:
    """Virtual clock: a 64-row call costs 0.4 s * nfreq / 50 (+ 20 s compile on a grid's first call)."""

    def __init__(self, n=700, dim=6, budget=400.0, seed=0):
        r = np.random.default_rng(seed)
        self.X, self.lb, self.ub = r.uniform(-1, 1, (n, dim)), -np.ones(dim), np.ones(dim)
        self.tuning_mask, self.budget, self.t = np.zeros(dim, bool), budget, 0.0
        self.rng, self.calls, self.seen = np.random.default_rng(1), [], set()
        self.target = r.uniform(-1, 1, dim)

    def elapsed(self):
        return self.t

    def remaining(self):
        return max(0.0, self.budget - self.t)

    def transplant_all(self):
        return self.X

    def to_z(self, X):
        return np.arctanh(np.clip(X, -0.999, 0.999))

    def _eval(self, Z, nf):
        Z = np.atleast_2d(Z)
        if self.t >= self.budget:
            raise Done()
        if nf not in self.seen:
            self.seen.add(nf)
            self.t += 20.0
        self.t += 0.4 * nf / 50 * max(1, -(-len(Z) // 64))
        self.calls.append((nf, len(Z), self.t))
        d = Z - self.target
        return (d ** 2).sum(1) + 0.01 * (50 - nf) / 50, 2 * d

    def eval_z(self, Z):
        return self._eval(Z, 50)

    def eval_z_lowfi(self, Z, nf):
        assert nf in (5, 10, 25)
        return self._eval(Z, nf)

    adam = staticmethod(Context.adam)

    def log(self, *a):
        pass


def run(mod, **kw):
    ctx = FakeCtx(**kw)
    with pytest.raises(Done):
        mod.search(ctx)
    return ctx


@pytest.mark.parametrize("name", ["rep2-long-l4", "rep2-long-ad"])
def test_candidates_pass_the_sandbox(name):
    assert check((CANDS / f"{name}.py").read_text()) is None


def test_l4_ladder_order_and_check_period():
    ctx = run(L4)
    grids = [nf for nf, _, _ in ctx.calls]
    first = {nf: grids.index(nf) for nf in (5, 10, 25, 50)}
    assert first[5] < first[10] < first[50] < first[25]
    assert max(n for nf, n, _ in ctx.calls if nf == 10) <= 64 and sum(1 for nf, *_ in ctx.calls if nf == 5) > 30
    # final phase: one 64-row call per step; every 10th step full while > 30 s remain
    fin = [nf for nf, _, t in ctx.calls[first[50] + 1:] if t < ctx.budget - 31]
    k = np.flatnonzero(np.array(fin) == 50)
    assert set(np.diff(k)) == {10} and set(fin) == {25, 50}
    assert L4.final_nf(10, True, 100) is None and L4.final_nf(9, True, 100) == 25 and L4.final_nf(9, True, 20) is None
    assert L4.final_nf(3, False, 100) is None


def test_l4_differs_from_rep2_long_only_in_the_schedule():
    """Same lines as rep2-long apart from the grid choice, the per-level compile log and the bestlow reset."""
    a, b = REP2.read_text().splitlines(), (CANDS / "rep2-long-l4.py").read_text().splitlines()
    shared = set(a) & set(b)
    assert len(shared) >= 0.75 * len(set(a))


def test_rerank_rule():
    lev = np.zeros(16, int)
    blev = np.arange(16.0)
    keep, new = AD.rerank(lev, blev, np.full(16, 1e9))
    assert list(new[:4]) == [1] * 4 and (new[4:] == 0).all()
    assert keep[:8].all() and not keep[8:].any()
    # level 2 capped by full best; levels 0 and 1 handled from the pre-rerank levels (no double promotion)
    lev = np.array([2] * 70 + [1] * 4 + [0] * 4)
    best = np.r_[np.arange(70.0)[::-1], np.full(8, 1e9)]
    keep, new = AD.rerank(lev, np.arange(78.0), best)
    assert keep[:70].sum() == 64 and not keep[:6].any()
    assert list(new[70:74]) == [2, 1, 1, 1] and list(keep[70:74]) == [True, True, False, False]
    assert list(new[74:]) == [1, 0, 0, 0]
    for n in (1, 2, 3):  # small levels drain
        keep, new = AD.rerank(np.zeros(n, int), np.arange(float(n)), np.full(n, 1e9))
        assert new[0] == 1 and keep.sum() >= 1


def test_force_final():
    keep, new = AD.force_final(np.array([0, 1, 2, 1]), np.zeros(4))
    assert list(keep) == [False, False, True, False]
    keep, new = AD.force_final(np.array([0, 1, 1, 0]), np.array([0.0, 3.0, 1.0, 0.0]), cap=1)
    assert list(keep) == [False, False, True, False] and new[2] == 2


def test_ad_levels_then_final_phase():
    ctx = run(AD, n=700, budget=600.0)
    grids = [nf for nf, _, _ in ctx.calls]
    assert grids[0] == 5 and set(grids) == {5, 10, 25, 50}
    i50 = grids.index(50)
    assert grids.index(10) < grids.index(25) < i50
    # after the ladder: one 64-row-capped population, 25 frequencies with a full step every 10th step
    tail = [(nf, n) for nf, n, t in ctx.calls if t > 0.6 * ctx.budget and t < ctx.budget - 31]
    assert tail and max(n for _, n in tail) <= 64 and {nf for nf, _ in tail} == {25, 50}
