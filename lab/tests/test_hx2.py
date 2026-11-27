"""HX2 measures, Thresholdout and controller logic (pure functions; no cluster, no model calls)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hx2"))

import controller as K  # noqa: E402
import measures as M  # noqa: E402
from thresholdout import Thresholdout  # noqa: E402

RACE = """
import numpy as np
def search(ctx):
    z = ctx.to_z(ctx.resonate(ctx.transplant_all()))
    m = np.zeros_like(z); v = np.zeros_like(z)
    for s in range(1, 100):
        f, g = ctx.eval_z(z)
        keep = np.argsort(f)[: max(64, len(f) // 4)]
        z, m, v = z[keep], m[keep], v[keep]
        m, v, d = ctx.adam(m, v, g[keep], s)
        z = z - 0.2 * d
"""
RACE_RENAMED = RACE.replace("keep", "idx").replace("0.2", "0.3").replace("100", "500")
LBFGS = """
from scipy.optimize import minimize
def search(ctx):
    x0 = ctx.rng.normal(size=ctx.dim)
    minimize(lambda z: ctx.eval_z(z[None])[0][0], x0, jac=lambda z: ctx.eval_z(z[None])[1][0], method="L-BFGS-B")
"""


def test_gate_requires_confirmed_mean_and_no_worse_case():
    inc = {"c2": [-0.5, -0.5], "c4": [-0.3, -0.3]}
    assert M.gate({"c2": [-0.6, -0.6], "c4": [-0.35, -0.33]}, inc)[0]
    ok, why = M.gate({"c2": [-0.9, -0.9], "c4": [-0.2, -0.2]}, inc)  # deeper mean, worse on c4
    assert not ok and "single-task" in why
    assert not M.gate({"c2": [-0.7, -0.3], "c4": [-0.3, -0.3]}, inc)[0]  # first run looked better, re-run did not
    assert M.gate({"c2": [-0.1], "c4": [0.2]}, None)[0]


def test_confirmed_noise_and_balance():
    m, pc, noise = M.confirmed({"a": [-0.4, -0.6], "b": [-0.2, -0.2]})
    assert abs(m + 0.35) < 1e-12 and abs(noise - 0.1) < 1e-12
    b = M.balance({"a": -0.6, "b": 0.1}, {"a": -0.3, "b": 0.0})
    assert b["single_task"] and abs(b["top_share"] - 1.0) < 1e-12 and abs(b["worst"] - 0.1) < 1e-12


def test_code_measures_see_structure_not_names():
    assert M.ast_similarity(RACE, RACE_RENAMED) == 1.0
    assert M.ast_similarity(RACE, LBFGS) < 0.2
    s = M.scaffold(RACE)
    assert s["lib_race"] and s["resonate"] and not s["eval_z_lowfi"]
    assert not M.scaffold(LBFGS)["lib_race"]
    assert M.n_constants(RACE) == 4  # 100, 64, 4, 0.2


def test_curve_shape_and_near_duplicates():
    tr = [(100, 0.5, 64), (400, -0.2, 640), (800, -0.4, 6400)]
    s = M.curve_shape(tr, 900)
    assert s[-2] == 0.0 and abs(s[0] - 0.9) < 1e-12 and M.curve_shape([(300, 1.0, 1)], 900)[0] is None and abs(s[-1] - 100 / 900) < 1e-12
    env = {"design": 0.05, "curve": 0.1}
    assert M.near_duplicate({"design": 0.04, "curve": 0.05, "donors": 0.9}, env)
    assert not M.near_duplicate({"design": 0.2, "curve": 0.05}, env)
    d = {("a", "b"): {"design": 0.01}, ("a", "c"): {"design": 0.3}, ("b", "c"): {"design": 0.3}}
    g = M.clusters(["a", "b", "c"], lambda x, y: d[(x, y)], {"design": 0.05})
    assert g == [["a", "b"], ["c"]]


def test_thresholdout_flags_large_gaps_and_is_reproducible():
    t = Thresholdout(T=0.1, sigma=1e-6)
    assert t.query("ok", -0.4, -0.38) is True
    assert t.query("overfit", -0.4, 0.2) is False
    assert t.query("better hidden", -0.4, -0.9) is True  # one-sided
    assert t.spent == 1 and t.query("none", None, -0.1) is None
    u = Thresholdout(T=0.1, sigma=0.03, seed=5)
    v = Thresholdout(T=0.1, sigma=0.03, seed=5)
    assert [u.query(str(i), 0, g) for i, g in enumerate((0.05, 0.12, 0.2))] == \
        [v.query(str(i), 0, g) for i, g in enumerate((0.05, 0.12, 0.2))]


def rec(rnd, runs, mode="free", novel=False, incumbent=False, line=None, cluster=1):
    return dict(round=rnd, runs=runs, mode=mode, novel=novel, incumbent=incumbent, line=line, cluster=cluster)


def test_controller_modes_and_three_attempt_lines():
    r1 = rec(1, {"c2": [-0.3, -0.3]}, novel=True, incumbent=True)
    assert K.next_mode([]) == ("free", None)
    assert K.next_mode([r1]) == ("exploit", None)
    r2, r3 = rec(2, {"c2": [-0.2]}, "exploit"), rec(3, {"c2": [-0.1]}, "exploit")
    assert K.next_mode([r1, r2, r3]) == ("explore", None)
    r4 = rec(4, {"c2": [0.5]}, "explore", novel=True, cluster=2)
    assert K.line_for("exploit", None, rec(9, {}, "exploit", novel=True, cluster=3), [r1]) is None
    assert K.line_for("explore", None, rec(9, {}, "explore", cluster=1), [r1]) is None  # landed in incumbent cluster
    r4["line"] = K.line_for("explore", None, r4, [r1, r2, r3])
    assert r4["line"] == 1 and K.next_mode([r1, r2, r3, r4]) == ("nurture", 1)
    r5 = rec(5, {"c2": [0.3]}, "nurture", line=1, cluster=2)
    r6 = rec(6, {"c2": [0.1]}, "nurture", line=1, cluster=2)
    assert K.next_mode([r1, r2, r3, r4, r5]) == ("nurture", 1)
    assert K.next_mode([r1, r2, r3, r4, r5, r6]) == ("exploit", None)  # line used its three attempts
    r7, r8 = rec(7, {"c2": [0.0]}, "exploit"), rec(8, {"c2": [0.0]}, "exploit")
    assert K.next_mode([r1, r2, r3, r4, r5, r6, r7, r8]) == ("explore", None)


def test_challenger_needs_feasible_runs_below_confirmed_incumbent():
    r1 = rec(1, {"c2": [-0.3, -0.35], "c4": [-0.2, -0.2]}, incumbent=True)
    assert K.challenger(rec(2, {"c2": [-0.4], "c4": [-0.25]}), [r1])
    assert not K.challenger(rec(3, {"c2": [-0.4], "c4": [None]}), [r1])
    assert not K.challenger(rec(4, {"c2": [-0.2], "c4": [-0.2]}), [r1])


def test_thresholdout_v2_reads_the_sign_of_the_hidden_gain():
    t = Thresholdout(T=0.1, sigma=1e-6)
    assert t.query_sign("agree", -0.20, -0.15) is True and t.spent == 0
    assert t.query_sign("shrinks but holds", -0.60, -0.30) is True and t.spent == 1
    assert t.query_sign("gone on hidden", -0.30, 0.10) is False and t.spent == 2
    assert t.query_sign("no dev gain", 0.05, 0.02) is False


def test_v3_tolerance_admits_gains_within_rerun_noise():
    inc = {"c2": [-0.5, -0.5], "c4": [-0.3, -0.3]}
    ch = {"c2": [-0.6, -0.6], "c4": [-0.29, -0.29]}
    assert not M.gate(ch, inc)[0]
    assert M.gate(ch, inc, tol=0.02)[0]
    tol, n = M.rerun_tolerance([(0.0, 0.1), (0.0, -0.02), (0.5, 0.5), (None, 1.0)], q=50)
    assert n == 3 and abs(tol - 0.02) < 1e-12
