"""anneal40's global stage (lab/gs1/anneal.py) on a cheap quadratic stand-in for the HX1 Context."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/hx1"))
from context import BudgetExhausted, Context  # noqa: E402


def load():
    spec = importlib.util.spec_from_file_location("gs1_anneal_t", ROOT / "lab/gs1/anneal.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FakeCtx:
    """Each evaluation advances a virtual clock; merit = distance to 0.3 in z (tunings ignored)."""

    def __init__(self, n=700, dim=6, budget=400.0):
        self.lb, self.ub = np.zeros(dim), np.ones(dim)
        self.tuning_mask = np.array([False] * (dim - 2) + [True, True])
        self.rng = np.random.default_rng(0)
        self.X = self.rng.uniform(0.1, 0.9, (n, dim))
        self.t, self.budget, self.calls, self.logs, self.full = 0.0, budget, [], [], []

    def elapsed(self):
        return self.t

    def remaining(self):
        return self.budget - self.t

    def transplant_all(self):
        return self.X

    def to_z(self, X):
        return np.log(X / (1 - X))

    def _f(self, Z, cost):
        if self.t >= self.budget:
            raise BudgetExhausted()
        self.t += cost * len(Z) / 64
        d = Z[:, ~self.tuning_mask] - 0.3
        return np.sum(d ** 2, 1), np.concatenate([2 * d, np.ones((len(Z), 2))], 1)

    def eval_z_lowfi(self, Z, nfreq):
        self.calls.append(("low", len(Z)))
        return self._f(Z, 0.2)

    def eval_z(self, Z):
        self.calls.append(("full", len(Z)))
        f, g = self._f(Z, 1.0)
        self.full.append(f.min())
        return f, g

    adam = staticmethod(Context.adam)

    def log(self, *m):
        self.logs.append(m)


def test_requires_calibration():
    mod = load()
    assert mod.SIGMA0 == 0.05
    mod.SIGMA0 = None
    with pytest.raises(RuntimeError):
        mod.search(FakeCtx())


def test_pinned_hash():
    import hashlib
    src = (ROOT / "lab/gs1/runner_anneal.py").read_text()
    assert hashlib.sha256((ROOT / "lab/gs1/anneal.py").read_bytes()).hexdigest() in src


def test_stage_runs_cuts_and_respawns():
    mod = load()
    mod.SIGMA0, mod.RESPAWN_S = 0.1, 5.0
    ctx = FakeCtx()
    tz = ctx.to_z(ctx.X)[:, 4:].copy()
    with pytest.raises(BudgetExhausted):
        mod.search(ctx)
    rungs = [m[1] for m in ctx.logs if m[0] == "anneal rung"]
    assert rungs[:2] == [352, 176] and rungs[-1] == 128  # 704 padded -> halving to 128
    full = [n for k, n in ctx.calls if k == "full"]
    assert full[0] == 128 and set(full[1:]) == {64}
    assert ctx.full[-1] < 0.05  # converges near the optimum as the temperature cools


def test_calibration_logs_early_step():
    import os
    mod = load()
    os.environ["GS1_ANNEAL_CALIBRATE"] = "1"
    try:
        ctx = FakeCtx()
        with pytest.raises(BudgetExhausted):
            mod.search(ctx)
    finally:
        del os.environ["GS1_ANNEAL_CALIBRATE"]
    cal = [m for m in ctx.logs if m[0] == "anneal calibration rms_early_step"]
    assert len(cal) == 1 and 0.05 < cal[0][-1] <= 0.11
