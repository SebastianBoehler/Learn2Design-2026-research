"""Narrow tests of the HX3 campaign (lab/hx3): brief variants, ctx.blocks stages on a toy objective, plan lines,
fresh-set disjointness. GPU behaviour is checked by the round-0 controls on Leonardo, not here."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pytest

HX3 = Path(__file__).resolve().parents[1] / "hx3"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hx1"))
sys.path.insert(0, str(HX3))
import blocks as BL  # noqa: E402
import briefs  # noqa: E402
import budget as BG  # noqa: E402
from sandbox import check  # noqa: E402

DIM, CHUNK = 6, 8


def toy_ctx(eval_budget=4000.0, n_lib=40):
    target = np.linspace(-0.5, 0.5, DIM)

    def f(z):
        return np.sum((np.tanh(z) - target) ** 2, axis=1), 2 * (np.tanh(z) - target) / np.cosh(z) ** 2

    lb, ub = np.full(DIM, -360.0), np.full(DIM, 360.0)
    rng = np.random.default_rng(0)
    lib = [dict(topology="X", kv={"x": rng.uniform(-300, 300, DIM)}, loss=-0.1) for _ in range(n_lib)]
    lib += lib[:5]  # duplicates are removed by starts(dedup=True)
    clock = BG.EvalBudgetClock(time.time(), eval_budget=eval_budget, ref_rate=10.0)
    ctx = BG.Context3(f, CHUNK, clock, [f"k{i}" for i in range(DIM)], ["tuning", "tuning"] + ["mass"] * (DIM - 2),
                      [None] * DIM, lb, ub, "T", lib, lambda kv, keys, lb, ub: kv["x"], 3,
                      lambda nf: f, None, lowfi_cost={5: 0.1, 10: 0.2, 25: 0.5})
    ctx.blocks = BL.Blocks(ctx)
    return ctx


def run_search(code, ctx):
    ns = {}
    exec(compile(code, "cand", "exec"), ns)  # noqa: S102  (test of our own brief code)
    with pytest.raises(BG.BudgetExhausted):
        ns["search"](ctx)


@pytest.mark.parametrize("i", [0, 1])
def test_block_examples_pass_sandbox_and_run(i):
    code = briefs.block_examples()[i]
    assert check(code) is None
    ctx = toy_ctx()
    run_search(code, ctx)
    assert ctx.clock.evals > 0 and np.isfinite(ctx.clock.best) and ctx.lowfi_evals > 0


def test_starts_snap_dedup_fresh():
    ctx = toy_ctx()
    X = ctx.blocks.starts(n_fresh=10)
    assert len(X) == 40 + 10  # 5 duplicates removed
    assert np.allclose(np.abs(X[-10:, :2]), 360.0 * (1 - 2 * BL.TUNING_SAT))
    pool = ctx.blocks.pool(X)
    assert pool.n % 64 == 0 and pool.n >= 50


def test_cut_and_race_keep_floor():
    ctx = toy_ctx(eval_budget=1e6)
    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=200))
    B.race(pool, until=0.01, rung_steps=3, floor=64)
    assert pool.n == 64
    B.rerank_full(pool, keep=16)
    assert pool.n == 16 and np.all(pool.full < BL.BIG)


def test_brief_variants_differ_only_as_registered():
    t = {v: briefs.task_text(v, "- ctl: -0.5") for v in briefs.VARIANTS}
    assert all("10 minutes" in x and "eight development topologies" in x for x in t.values())
    assert not any("Good published teams" in x for x in t.values())
    assert "ponderomotive" not in t["V4"] and "global search" not in t["V4"].lower() and "Controls" not in t["V4"]
    assert "-0.87" in t["V2"] and "ponderomotive" in t["V2"] and "-0.87" not in t["V1"]
    assert "### rep2-long" in t["V1"] and "### rep2-long" in t["V2"] and "### rep2-long" not in t["V3"]
    assert "ctx.blocks" in t["V3"] and "ctx.blocks" not in t["V1"]
    assert t["V2"].startswith(t["V1"].split("## Related work")[0].split("## The goal")[0])


def test_plan_lines():
    import campaign as K
    line = K.ev_line("r3-c1-V1", "cands/r01-a/V1.py", 98591154, 600, opt_seed=2028)
    name, kill, script, *rest = line.split()
    assert name == "r3-c1-V1" and int(kill) == 1440 and script == "@H@/evaluator.py"
    assert "--cache-root" in rest and rest[-2:] == ["--out", "@O@/r3-c1-V1.json"] and "2028" in rest
    assert "--cache-root" not in K.ev_line("f3-c1-x", "c.py", 1, 1800, cache=False)
    assert K.ctl_line("f3-c1-ctl", 1, 2).split()[1] == "2700"
    assert [c for c, _ in K.DEV] == ["r3-c1", "r3-c2", "r3-c3", "r3-c4", "r3-c5", "r3-c7", "r3-c8", "r3-c9"]


def test_fresh_set3_disjoint():
    f2 = HX3.parents[1] / ".journal/day-review-20261011/fused2"
    p = f2 / "data/hx3-20261128/fresh3-cases.json"
    if not p.exists():
        pytest.skip("fresh set 3 not drawn")
    new = {c["topology_seed"] for c in json.loads(p.read_text())["cases"]}
    old = set()
    for q in ("data/hx1-20261126/fresh-cases.json", "data/hx2-20261127/test-cases.json"):
        old |= {c["topology_seed"] for c in json.loads((f2 / q).read_text())["cases"]}
    for r in ("r3cases.txt", "r4cases.txt"):
        old |= {int(l.split()[1]) for l in (f2 / r).read_text().splitlines()}
    assert len(new) == 10 and not new & old
