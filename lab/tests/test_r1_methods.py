"""R1 search methods run end to end on a fake objective (HX1 Context, simulated clock) and pass the HX5 sandbox."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/hx1"))
from context import BudgetExhausted, Context  # noqa: E402

METHODS = sorted((ROOT / "lab/r1").glob("*.py"))


class FakeClock:
    """Advances simulated time per evaluated row, so a 600 s budget runs in well under a second."""

    def __init__(self, budget, per_row=0.004):
        self.t, self.budget, self.per_row = 0.0, budget, per_row
        self.best, self.best_z, self.trace, self.evals, self.first_eval_s = np.inf, None, [], 0, None

    def elapsed(self):
        return self.t

    def out(self):
        return self.t >= self.budget

    def see(self, merits, z):
        self.t += self.per_row * len(merits)
        self.evals += len(merits)
        ok = np.where(merits < 1000.0, merits, np.inf)
        j = int(np.argmin(ok))
        if ok[j] < self.best:
            self.best, self.best_z = float(ok[j]), np.array(z[j])


def make_ctx(dim=24, n_lib=300, budget=600.0, seed=0):
    rng = np.random.default_rng(seed)
    kinds = (["reflectivity", "tuning", "mass", "length"] * dim)[:dim]
    keys = [f"'m{i // 4:02d}{'sus' if k == 'mass' else ''}'|'{k}'" for i, k in enumerate(kinds)]
    lb = np.array([{"reflectivity": 0.0, "tuning": -360.0, "mass": 0.01, "length": 0.1}[k] for k in kinds])
    ub = np.array([{"reflectivity": 1.0, "tuning": 360.0, "mass": 200.0, "length": 4000.0}[k] for k in kinds])
    target = rng.normal(0, 3, dim)

    def vg(z):
        d = z - target
        return np.sum(d * d, 1) / dim - 1.0, 2 * d / dim

    clock = FakeClock(budget)
    lib = [dict(kv={k: float(lb[j] + (ub[j] - lb[j]) * rng.random()) for j, k in enumerate(keys)}, loss=-0.5,
                topology="ABCDEFGHI-LSSLSSSSDSSL"[: 1 + (_ % 22)]) for _ in range(n_lib)]

    def transplant(kv, ks, lo, hi):
        return np.array([kv[k] for k in ks])

    ctx = Context(vg, 64, clock, keys, kinds, ["r"] * dim, lb, ub, "ABCDEFGHI-LSSLSSSSDSSL", lib, transplant, 1,
                  lowfi_factory=lambda nf: (lambda z: vg(z)))
    ctx.diag_cols = ("feasible", "n_hard_at_limit", "max_hard_MW", "n_gt_1MW", "n_soft_at_limit", "legs_gt3MW",
                     "legs_gt1MW", "series3", "lock_frac")
    ctx.donor_diag = [None if i % 7 == 0 else [1, i % 3, 3.5, 4, 0, i % 2, 2, 0, 0.6] for i in range(n_lib)]
    lowfi = ctx.eval_z_lowfi

    def lowfi_timed(Z, nf):  # low fidelity costs a fifth of a full row
        clock.t += 0.0008 * len(np.atleast_2d(Z))
        if clock.out():
            raise BudgetExhausted()
        return lowfi(Z, nf)
    ctx.eval_z_lowfi = lowfi_timed
    return ctx


@pytest.mark.parametrize("path", METHODS, ids=lambda p: p.stem)
def test_method_runs_and_improves(path):
    spec = importlib.util.spec_from_file_location(f"r1_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.path.insert(0, str(ROOT / "lab/hx5"))
    import hx5_frame
    assert hx5_frame.check(path.read_text()) is None
    ctx = make_ctx()
    with pytest.raises(BudgetExhausted):
        mod.search(ctx)
    assert np.isfinite(ctx.clock.best) and ctx.clock.best < 0.5
