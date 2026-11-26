"""Narrow tests of the HX1 harness core (lab/hx1): sandbox check, context/clock scoring, controller, parser."""
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
import pytest

HX1 = Path(__file__).resolve().parents[1] / "hx1"
sys.path.insert(0, str(HX1))
from archive import Archive, Controller  # noqa: E402
from context import BudgetExhausted, Clock, Context  # noqa: E402
from sandbox import check  # noqa: E402
from task import parse  # noqa: E402

DIM, CHUNK = 6, 4
KINDS = ["tuning", "reflectivity", "tuning", "length", "mass", "power"]


def fake_ctx(budget=1.0, infeasible_above=5.0):
    calls = []

    def vg(z):
        assert len(z) == CHUNK
        calls.append(len(z))
        f = np.sum((z - 1.0) ** 2, axis=1)
        return np.where(f < infeasible_above, f, 1000.0 + f), 2 * (z - 1.0)
    lb, ub = np.full(DIM, -360.0), np.full(DIM, 360.0)
    lib = [dict(topology="X", kv={f"k{i}": 10.0 * i for i in range(DIM)}, loss=-0.5)]
    clock = Clock(time.time(), budget)
    ctx = Context(vg, CHUNK, clock, [f"k{i}" for i in range(DIM)], KINDS, [None] * DIM, lb, ub, "TOPO", lib,
                  lambda kv, keys, lb, ub: np.array([kv[k] for k in keys]), 7)
    return ctx, clock, calls


def test_sandbox_rejects_escapes():
    ok = "import numpy as np\ndef search(ctx):\n    ctx.eval_z(np.zeros((1, ctx.dim)))\n"
    assert check(ok) is None
    assert "import" in check("import os\ndef search(ctx): pass")
    assert "import" in check("from subprocess import run\ndef search(ctx): pass")
    assert "underscore" in check("def search(ctx):\n    ctx.clock.__dict__")
    assert "underscore" in check("def search(ctx):\n    ctx._x = 1")
    assert "not allowed" in check("def search(ctx):\n    open('x')")
    assert "not allowed" in check("def search(ctx):\n    getattr(ctx, 'clock')")
    assert "search" in check("def solve(ctx): pass")


def test_clock_scores_only_feasible_and_pads():
    ctx, clock, calls = fake_ctx(budget=600)
    z = np.zeros((5, DIM))
    z[0] = 1.0  # merit 0, feasible
    z[1] = -5.0  # infeasible (merit > 1000)
    m, g = ctx.eval_z(z)
    assert m.shape == (5,) and g.shape == (5, DIM) and calls == [CHUNK, CHUNK]
    assert clock.best == 0.0 and clock.evals == 5 and len(clock.trace) == 1
    ctx.eval_z(np.full((1, DIM), -5.0))
    assert clock.best == 0.0
    assert clock.marks()["300"] == 0.0 and "1800" not in clock.marks()


def test_budget_raises_base_exception():
    ctx, clock, _ = fake_ctx(budget=0.0)
    with pytest.raises(BudgetExhausted):
        try:
            ctx.eval_z(np.zeros((1, DIM)))
        except Exception:  # a candidate's broad except must not swallow the stop
            pytest.fail("BudgetExhausted caught as Exception")


def test_resonate_and_charts():
    ctx, _, _ = fake_ctx()
    X = np.array([[10.0, 0.5, -3.0, 1.0, 1.0, 1.0], [0.0, 0.5, 0.0, 1.0, 1.0, 1.0]])
    R = ctx.resonate(X)
    assert abs(R[0, 0]) > 359.99 and R[0, 0] > 0 and R[0, 2] < -359.99
    assert np.all(R[:, 1] == 0.5) and abs(R[1, 0]) > 359.99
    assert np.allclose(ctx.to_x(ctx.to_z(X[:, :])), X, atol=1e-6)
    assert np.allclose(ctx.transplant(ctx.library[0]), 10.0 * np.arange(DIM))


@pytest.mark.parametrize("ctrl", ["lib_halving", "resonly_halving"])
def test_controls_run_until_budget(ctrl):
    spec = importlib.util.spec_from_file_location(ctrl, HX1 / "controls" / f"{ctrl}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert check((HX1 / "controls" / f"{ctrl}.py").read_text()) is None
    ctx, clock, _ = fake_ctx(budget=0.5, infeasible_above=1e9)
    with pytest.raises(BudgetExhausted):
        mod.search(ctx)
    assert clock.evals > 0 and np.isfinite(clock.best)


def test_controller_explore_after_stagnation_and_exploit():
    arch, ctl = Archive(), Controller(k=2)
    seq = [("LIB", 0.5, "normal"), ("LIB", 0.6, "normal"), ("LIB", 0.7, "normal")]
    nxt = None
    for i, (fam, s, mode) in enumerate(seq, 1):
        arch.add(i, fam, "t", s, "ok")
        nxt = ctl.update(arch, i, fam, s, mode)
    assert nxt == "explore" and ctl.banned == "LIB"
    arch.add(4, "POP", "t", 0.9, "ok")
    assert ctl.update(arch, 4, "POP", 0.9, "explore") == "exploit"  # new family beats its own (empty) best
    arch.add(5, "POP", "t", 0.95, "ok")
    assert ctl.update(arch, 5, "POP", 0.95, "exploit") == "normal"


def test_parse():
    t, m, c = parse("TITLE: A\nMECHANISM: does B.\n\n```python\ndef search(ctx):\n    pass\n```")
    assert t == "A" and m == "does B." and c.startswith("def search")
