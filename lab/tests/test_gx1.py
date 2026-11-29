"""Narrow tests of GX1 (lab/gx1): draw seeds, the PE term and picks, the SPLIT window clock and half hand-over."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / ".journal/day-review-20261011/fused2", ROOT / "lab/ct1", ROOT / "lab/gx1"):
    sys.path.insert(0, str(p))
import gx1_pe as PE  # noqa: E402
from gx1_clock import WindowView  # noqa: E402


class FakeObj:
    def __init__(self, budget=100.0):
        self.time_elapsed, self._max_time, self.calls = 0.0, budget, []
        self.power_thresholds = dict(hard=3.5e6, soft=2e3, detector=1.0)

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self._max_time

    def vmap_value_and_grad_aux(self, z):
        z = np.asarray(z)
        self.calls.append(len(z))
        n = len(z)
        hard = np.zeros((n, 5, 1))
        for i in range(n):  # row i has (i mod 4) components at the limit
            hard[i, :i % 4, 0] = 3.5e6
        return np.full(n, -0.1), np.zeros_like(z), dict(is_feasible=np.ones(n, bool), penalty=np.zeros(n),
                                                       power_values=dict(hard=hard))


def test_draw_seeds():
    assert PE.draw_seed(123, 1, 0) == 123
    s = {PE.draw_seed(123, d, h) for d in (1, 2, 3) for h in (0, 1)}
    assert len(s) == 6 and PE.draw_seed(123, 2, 1) == PE.draw_seed(123, 2, 1)
    with pytest.raises(ValueError):
        PE.draw_seed(1, 0)


def test_near_limit_counts_and_score():
    P = np.array([[[3.5e6], [3.2e6], [1e6]], [[3.0e6], [np.nan], [0.0]]])
    assert PE.near_limit_counts(P, 2).tolist() == [2, 0]
    with pytest.raises(ValueError):
        PE.near_limit_counts(P, 3)
    s = PE.pe_score([-0.5, 0.3, np.inf], [3, 3, 3], 0.1)
    assert s[0] == pytest.approx(-0.2) and s[1] == 0.3 and np.isinf(s[2])  # unlocked rows keep their merit


def test_pe_pick_lambda0_is_ct1_tracker_pick():
    import global_phase as GP
    rng = np.random.default_rng(0)
    z, m = rng.normal(0, 3, (64, 6)), rng.normal(-0.3, 0.2, 64)
    t = GP.Tracker()
    t.see_call(z, m)
    z_ct1, m_ct1, info = t.pick()
    keep, nd = PE.pe_pick(m, rng.integers(0, 6, 64), z, 0.0, 16)
    assert np.array_equal(z[keep], z_ct1) and nd == info["n_distinct"]


def test_pe_rows_lambda0_is_commit_rows_and_lambda_reorders():
    from s2ft_base import commit_rows
    z = np.stack([np.full(4, v) for v in (-4.0, -1.0, 0.5, 2.0, 4.0)])
    best = np.array([-0.50, -0.45, -0.40, 0.2, -0.1])
    term = np.array([5, 0, 1, 0, 0])
    assert PE.pe_rows(best, term, z, 0.0, 3) == commit_rows(best, z, 3, 0.05) == [0, 1, 2]
    assert PE.pe_rows(best, term, z, 0.1, 3) == [1, 2, 4]  # row 0 pays 0.5; unlocked row 3 never enters


def test_window_view():
    o = FakeObj(100.0)
    v = WindowView(o, 0.0, 50.0)
    o.time_elapsed = 20.0
    assert v.budget_progress_fraction == pytest.approx(0.4) and v.time_left == 30 and not v.budget_exceeded
    assert v._max_time == 50 and v.power_thresholds["hard"] == 3.5e6
    o.time_elapsed = 50.0
    assert v.budget_exceeded
    v.open(52.0, 48.0)
    assert v.time_elapsed == 0.0 and not v.budget_exceeded and v.budget_progress_fraction == 0.0
    o.time_elapsed = 76.0
    assert v.budget_progress_fraction == pytest.approx(0.5)
    o.time_elapsed = 100.0
    assert v.budget_exceeded
    v.foo = 3
    assert o.foo == 3


def gx(**k):
    import gx1_algo
    return gx1_algo.GX1(policy="global", global_frac=0.4, threshold=-0.3, topology_seed=5, steered_path="x",
                        k_steps=32, commit_rows_x=4, **k)


def test_patched_phase_uses_draw_seed_and_restores():
    import global_phase as GP
    a = gx(draw=2)
    orig = (GP.fresh_starts, GP.RaceContext, GP.Tracker)
    lb, ub, tm = np.zeros(3), np.ones(3), np.array([False, False, True])
    with a._patched_phase():
        x_new = GP.fresh_starts(4, lb, ub, tm, 5)
    assert (GP.fresh_starts, GP.RaceContext, GP.Tracker) == orig
    assert not np.allclose(x_new, orig[0](4, lb, ub, tm, 5))
    assert np.allclose(x_new, orig[0](4, lb, ub, tm, PE.draw_seed(5, 2, 0)))
    a1 = gx(draw=1)
    with a1._patched_phase():
        assert np.allclose(GP.fresh_starts(4, lb, ub, tm, 5), orig[0](4, lb, ub, tm, 5))


def test_pe_handover_pick_and_commit_rows():
    import global_phase as GP
    a = gx(pe_lambda=0.1)
    a.obj, a.race_chunk, a.cs = FakeObj(), 64, 16
    a._track = lambda loss, feas: None
    rng = np.random.default_rng(1)
    z, m = rng.normal(0, 3, (64, 6)), np.linspace(-0.6, -0.3, 64)
    with a._patched_phase():
        t = GP.Tracker()
        t.see_call(z, m)
        zp, mp, info = t.pick()
    h = a.gx1["handover"][0]
    assert info["pe"] and a.obj.calls == [64] and h["term"][:4] == [0, 1, 2, 3]
    assert h["pick"][0] == 0 and 3 not in h["pick"][:4]  # row 3: -0.586 + 0.3 drops behind
    assert h["pick_merit"][:4] == [0, 1, 2, 3]


def test_split_runs_half_b_in_the_rest_of_the_budget(monkeypatch):
    from algo import CT1
    a = gx(split=True)
    o = FakeObj(100.0)
    a.obj, a.rng, a.best_feasible, a.stats = o, None, -0.2, dict(fused_steps=0)
    a.gx1["optimizer_seed_used"] = 77
    seen = []

    def init(self, library, orbit):
        seen.append(("init", self.obj.t0, self.obj.length, self._race_seed()))
        return np.zeros((16, 3)), np.zeros(16)

    def loop(self, z, m):
        o.time_elapsed = self.obj.t0 + self.obj.length + 1.0  # the window runs out (one call overshoots)
        seen.append(("loop", o.time_elapsed))

    monkeypatch.setattr(CT1, "_initialize_chains_x", init)
    monkeypatch.setattr(CT1, "_main_loop", loop)
    a._initialize_chains_x(None, None)
    a._main_loop(None, None)
    assert seen[0] == ("init", 0.0, 50.0, 5)
    assert seen[2] == ("init", 51.0, 49.0, PE.draw_seed(5, 1, 1))
    assert [h["half"] for h in a.gx1["halves"]] == [0, 1] and a.gx1["halves"][1]["end_t"] == 101.0
    assert a.rng is not None


def test_runner_parse():
    import gx1_runner
    g, rest = gx1_runner.parse(["--draw", "2", "--split", "--policy", "global", "--budget", "10"])
    assert g.draw == 2 and g.split and g.pe_lambda is None and rest == ["--policy", "global", "--budget", "10"]


def load_mod(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"gx1t_{name}", ROOT / f"lab/gx1/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_plan_lines():
    C = load_mod("gx1_campaign")
    f = C.plan_lines()
    r4 = [l.split() for l in f["r4"]]
    assert len(r4) == 50 and len({l[0] for l in r4}) == 50 and all(l[4] == "14400" for l in r4)
    assert not any(l[0].startswith("base-d1") for l in r4)  # GS1-G global40 is BASE draw 1
    c58d1 = [l for l in f["r4"] if l.startswith("c58-d1-")]
    assert all(" ct1 " in l and l.endswith("--threshold -9 --steered frozen/steered-r14.py") for l in c58d1)
    pe = C.pe_lines(0.03)
    assert len(pe) == 20 and all("--pe-lambda 0.03 --policy global --global-frac 0.40 --threshold -0.3" in l
                                 for l in pe)
    assert len(f["cal"]) == 12 and not any("r4-" in l for l in f["cal"])
    seeds = {c: (str(t), str(o)) for c, t, o in C.R4}
    assert all((l[2], l[3]) == seeds[l[0].split("-d")[1][2:]] for l in r4)


def test_readout_contrast_and_split(tmp_path, monkeypatch):
    RO = load_mod("gx1_readout")
    monkeypatch.setattr(RO, "GS1G", tmp_path / "gs1g")
    raw = tmp_path / "raw"
    for i, c in enumerate(RO.R4):
        for arm in RO.ARMS:
            for d in (1, 2):
                p = RO.run_path(arm, d, c, raw)
                p.parent.mkdir(parents=True)
                v = -0.5 - (0.1 if arm == "split" else 0.0) - 0.01 * d
                p.write_text(json.dumps(dict(status="success", curve=[[100.0, -0.1], [7000.0, v]])))
    runs, missing = RO.load(raw)
    assert not missing and len(runs) == 80
    assert RO.arm_mean(runs, "split", "r4-c1", 14400) == pytest.approx(-0.615)
    d = [RO.arm_mean(runs, "split", c, 14400) - RO.arm_mean(runs, "base", c, 14400) for c in RO.R4]
    c = RO.contrast(d)
    assert c["mean"] == pytest.approx(-0.1) and c["wins"] == 10 and c["n"] == 10
    assert RO.at([[10, -0.2], [50, -0.4]], 30) == -0.2 and RO.at([[10, -0.2]], 5) is None
    r = dict(curve=[[10, -0.3], [60, -0.5], [120, -0.4]], ct1=dict(gx1=dict(halves=[dict(t0=0), dict(t0=50)])))
    assert RO.split_info(r) == dict(t_b=50, best_a=-0.3, best_b=-0.5, winner="B")
