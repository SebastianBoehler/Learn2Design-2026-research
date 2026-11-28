"""Narrow tests of GS1 (lab/gs1): the frozen run plan and the readout helpers."""
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/ct1"))


def load(name):
    spec = importlib.util.spec_from_file_location(f"gs1_{name}", ROOT / f"lab/gs1/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load("campaign")
R = load("readout")


def test_plan_covers_every_arm_and_case_once():
    files = C.plan_lines()
    four = [l.split() for l in files["leo-4h"]]
    assert len(four) == 50 and len({l[0] for l in four}) == 50
    assert {(l[0].rsplit("-r4-", 1)[0]) for l in four} == set(C.ARMS_4H)
    assert all(l[4] == "14400" for l in four)
    seeds = {c: (str(t), str(o)) for c, t, o in C.R4}
    assert all((l[2], l[3]) == seeds["r4-" + l[0].rsplit("-r4-", 1)[1]] for l in four)
    thirty = [l.split() for l in files["leo-30"]]
    assert len(thirty) == 14 and all(l[1] == "ctl" and l[4] == "1800" for l in thirty)
    assert {l[0] for l in thirty} >= {"ctl30-tx-c5", "ctl30-tx-c6", "ctl30-tx-c8", "ctl30-tx-c10"}
    assert [len(g) for g in C.groups(files["leo-4h"])] == [4] * 12 + [2]


def test_arm_flags():
    assert "--global-frac 0.40 --threshold -0.3" in C.ARMS_4H["global40"][2]
    assert "--threshold -9" in C.ARMS_4H["global40-c58"][2]  # never fires: commit at the 0.58 fallback
    sys.path.insert(0, str(ROOT / ".journal/day-review-20261011/fused2"))
    pytest.importorskip("jax")
    from algo import checks_for
    assert checks_for("global", 0.40) == (0.40, 0.43, 0.48, 0.53, 0.58)
    assert checks_for("global", 0.60) == (0.60,)
    assert checks_for("global", 0.25)[0] == 0.25 and checks_for("global", 0.25)[-1] == 0.58


def test_c58_policy_commits_only_at_fallback():
    import numpy as np
    from policy import should_commit
    best = np.array([-0.8, -0.6])
    assert not should_commit("global", [0, 1], best, 0.8, False, threshold=-9)
    assert should_commit("global", [0, 1], best, 0.8, True, threshold=-9)


def test_readout_helpers():
    cur = [(10, 0.5), (900, -0.2), (2000, -0.4)]
    assert R.at(cur, 900) == -0.2 and R.at(cur, 1800) == -0.2 and R.at(cur, 5) is None
    curves = {f"c{i}": {"a": [(1, -0.5 - i / 10)], "b": [(1, -0.4)]} for i in range(4)}
    p = R.paired(curves, list(curves), "a", "b", 10)
    assert p["n"] == 4 and p["deeper"] == 4 and p["mean"] == pytest.approx(-0.25)
    assert R.paired(curves, ["c0", "c1"], "a", "b", 10) is None
