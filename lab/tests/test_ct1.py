"""Narrow tests of CT1 (lab/ct1): commit policies, lead, lineage archive, the racing-phase adapters and the plan."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
CT1 = ROOT / "lab/ct1"
F2 = ROOT / ".journal/day-review-20261011/fused2"
sys.path.insert(0, str(CT1))
from policy import LineageArchive, distinct_locked, lead, lead_from_log, should_commit  # noqa: E402


def rows_for(best):
    z = np.stack([np.full(4, 3.0 * i) for i in range(len(best))])  # far apart in u
    return np.asarray(best, float), z


def test_policies_change_only_when():
    best, z = rows_for([-0.2, -0.1, 0.4, 1003.0])
    rows = distinct_locked(best, z, 4)
    assert rows == [0, 1]
    lv = lead(best, z)
    assert lv == pytest.approx(0.2)  # third lineage missing -> counts at 0
    assert should_commit("ctl", rows, best, lv, False)
    assert not should_commit("thr", rows, best, lv, False, threshold=-0.3)
    assert should_commit("thr", rows, best, lv, True, threshold=-0.3)  # fallback at 0.58
    assert should_commit("thr", rows, best, lv, False, threshold=-0.15)
    assert should_commit("global", rows, best, lv, False, threshold=-0.15)
    assert should_commit("rel", rows, best, lv, False, margin=0.2)
    assert not should_commit("rel", rows, best, lv, False, margin=0.21)
    assert not should_commit("never", rows, best, lv, True)
    assert not should_commit("ctl", [], best, lv, True)


def test_lead_matches_log_parse_and_merges_close_rows():
    best = np.array([-0.5, -0.49, -0.3, -0.2])
    z = np.stack([np.zeros(4), np.full(4, 1e-3), np.full(4, 3.0), np.full(4, -3.0)])  # rows 0, 1: one lineage
    assert distinct_locked(best, z, 3) == [0, 2, 3]
    assert lead(best, z) == pytest.approx(0.3)
    assert lead_from_log([-0.5, -0.3, -0.2]) == pytest.approx(0.3)
    assert lead_from_log([-0.2054, -0.0526]) == pytest.approx(0.2054)
    assert lead_from_log([]) is None and lead(np.array([0.1, 2.0]), np.zeros((2, 4))) is None


def test_lineage_archive():
    a = LineageArchive()
    a.update(np.array([-0.1, 0.5]), np.stack([np.zeros(3), np.ones(3)]))
    a.update(np.array([-0.2]), np.full((1, 3), 1e-3))  # same lineage, better
    a.update(np.array([-0.05]), np.full((1, 3), 4.0))  # new lineage
    s = a.summary()
    assert len(a) == 2 and s["best"] == pytest.approx(-0.2) and s["below_m03"] == 0


def test_commit_checks():
    sys.path.insert(0, str(F2))
    pytest.importorskip("jax")
    from algo import checks_for
    assert checks_for("ctl") == (0.33, 0.38, 0.43, 0.48, 0.53, 0.58)
    assert checks_for("never") == ()
    assert checks_for("global", 0.40) == (0.40, 0.43, 0.48, 0.53, 0.58)
    from s2ft_base import commit_rows
    rng = np.random.default_rng(1)
    for _ in range(50):
        best, z = rng.normal(0, 0.5, 16), rng.normal(0, 1, (16, 8)) * rng.choice([0.01, 3.0])
        assert distinct_locked(best, z, 4) == commit_rows(best, z, 4, 0.05)


def test_race_context_adapters_and_handoff():
    sys.path.insert(0, str(F2))
    from global_phase import BudgetExhausted, PhaseClock, RaceContext, Tracker, fresh_starts
    dim, chunk = 6, 4

    class Obj:
        t0 = time.time()
        budget_exceeded = False

        @property
        def time_elapsed(self):
            return time.time() - self.t0
    calls = []

    def vg(z):
        calls.append(len(z))
        f = np.sum((z - 1.0) ** 2, axis=1) - 1.0
        return f, 2 * (z - 1.0)
    lb, ub = np.full(dim, -360.0), np.full(dim, 360.0)
    tm = np.array([True, False, True, False, False, False])
    fx = fresh_starts(3, lb, ub, tm, 7)
    assert np.allclose(np.abs(fx[:, tm]), 360.0 * (1 - 4e-6)) and np.all(np.abs(fx[:, ~tm]) <= 360)
    lib = [dict(topology="X", kv={f"k{i}": 10.0 * i for i in range(dim)}, loss=-0.5)]
    clock, tr = PhaseClock(Obj(), 0.3), Tracker(n_track=8)
    ctx = RaceContext(vg, chunk, clock, [f"k{i}" for i in range(dim)], ["tuning"] * dim, [None] * dim, lb, ub, "T",
                      lib, lambda kv, keys, lb, ub: np.array([kv[k] for k in keys]), 7, fresh_x=fx, tracker=tr)
    assert ctx.transplant_all().shape == (4, dim)
    rng = np.random.default_rng(0)
    Z = rng.normal(0, 3, (8, dim))
    with pytest.raises(BudgetExhausted):
        for _ in range(10 ** 6):
            ctx.eval_z(Z)
            Z = Z - 0.1 * (Z - 1.0)
    assert set(calls) == {chunk} and clock.evals > 0 and clock.best < 0
    z, m, info = tr.pick(k=4)
    assert z.shape == (4, dim) and info["source"] == "per-index" and np.all(np.diff(m) >= 0) or info["n_distinct"] < 4
    assert m.min() == pytest.approx(tr.idx_m.min())


def load_ct1(name):
    """Import lab/ct1/<name>.py by path (other suites put modules with the same name on sys.path)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"ct1_{name}", CT1 / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_runner_requires_policy_args():
    parse = load_ct1("runner").parse
    c, rest = parse(["--policy", "thr", "--threshold", "-0.3", "--budget", "10"])
    assert c.threshold == -0.3 and rest == ["--budget", "10"]
    with pytest.raises(SystemExit):
        parse(["--policy", "rel"])
    with pytest.raises(SystemExit):
        parse(["--policy", "ctl", "--commit-start", "0.4"])


def test_equivalence_rule_on_h2h_logs():
    plan = load_ct1("plan")
    first_check, same_at_033 = plan.first_check, plan.same_at_033
    raw = F2 / "data/h2h-20261105/raw"
    if not raw.exists():
        pytest.skip("H2H raw not present")
    r = json.loads((raw / "ctl-r4-c2/result.json").read_text())  # 0.33 best -0.3842, lead 0.197
    assert first_check(r)[0] == pytest.approx(-0.3842)
    assert same_at_033("thr03", r, 0.08) and not same_at_033("thr05", r, 0.08) and same_at_033("rel", r, 0.08)
    assert not same_at_033("never", r, 0.08) and not same_at_033("thr03", dict(r, status="failed"), 0.08)
    assert not same_at_033("thr03", {}, 0.08)
