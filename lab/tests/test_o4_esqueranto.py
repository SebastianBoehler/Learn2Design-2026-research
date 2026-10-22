"""O4 esQueranto heralded-state testbed: objective parity, budget accounting, arms.

Run in .venv-o4 (esQueranto needs Python >= 3.12, JAX 0.7):
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-o4/bin/python -m pytest -q -o addopts='' lab/tests/test_o4_esqueranto.py
"""

import numpy as np
import pytest

pytest.importorskip("esQueranto")

import jax.numpy as jnp  # noqa: E402

from lab.transfer.o4_esqueranto import reference  # noqa: E402
from lab.transfer.o4_esqueranto.arms import ARMS, PipelineConfig, run_arm  # noqa: E402
from lab.transfer.o4_esqueranto.headstart import neighbour  # noqa: E402
from lab.transfer.o4_esqueranto.inspect_design import inspect  # noqa: E402
from lab.transfer.o4_esqueranto.instances import (  # noqa: E402
    archive_specs, pattern_of, target_state)
from lab.transfer.o4_esqueranto.instances import test_specs as make_test_specs  # noqa: E402
from lab.transfer.o4_esqueranto.objective import Template, compiled, mesh, output_dim, use_float64  # noqa: E402
from lab.transfer.o4_esqueranto.optimize import Tracker, first_hit, shuffle_same_type  # noqa: E402
from lab.transfer.o4_esqueranto.summarise import sign_test  # noqa: E402

use_float64()
SMALL = Template(modes=3, cutoff=12, displaced=True, amp_max=0.4, r_max=0.3, lam=0.0, leak_w=0.0)


def _low(tpl, seed, count=1):
    return tpl.random(np.random.default_rng(seed), count)


def test_mesh_counts():
    for m in (2, 3, 4, 5):
        assert len(mesh(m)) == m * (m - 1) // 2


def test_project_clips_and_wraps():
    lo, hi, per = SMALL.bounds
    x = np.full(SMALL.dim, 10.0)
    y = np.asarray(SMALL.project(x))
    assert np.allclose(y[~per], hi[~per])
    assert np.allclose(y[per], 10.0 - 4 * np.pi)


@pytest.mark.parametrize("pattern", [(1, 1), (2, 1)])
def test_reference_parity(pattern):
    """esQueranto heralded fidelity and probability equal the independent dense simulation."""
    d = output_dim(SMALL, pattern)
    value, _ = compiled(SMALL, pattern)
    for seed in range(3):
        x = _low(SMALL, seed)[0]
        rng = np.random.default_rng(100 + seed)
        t = rng.normal(size=d) + 1j * rng.normal(size=d)
        t /= np.linalg.norm(t)
        _, (f, p) = value(jnp.asarray(x[None]), jnp.asarray(t))
        state, p_ref = reference.heralded(SMALL, x, pattern, levels=18)
        assert abs(float(p[0]) - p_ref) < 1e-6 * max(p_ref, 1e-3) + 1e-9
        assert abs(float(f[0]) - reference.fidelity(state, t)) < 1e-6


def test_gradient_matches_finite_difference():
    tpl = Template(modes=3, cutoff=10, displaced=True, amp_max=0.6, r_max=0.5)
    spec = "cat:a=1.000:par=0:n=1,1"
    _, vg = compiled(tpl, pattern_of(spec))
    x = _low(tpl, 4)[0]
    target = jnp.asarray(target_state(tpl, spec))
    (loss, _), g = vg(jnp.asarray(x[None]), target)
    g = np.asarray(g[0])
    assert np.all(np.isfinite(g))
    value, _ = compiled(tpl, pattern_of(spec))
    h = 1e-6
    for i in (0, 3, tpl.dim - 2):
        e = np.zeros(tpl.dim)
        e[i] = h
        lp = float(value(jnp.asarray((x + e)[None]), target)[0][0])
        lm = float(value(jnp.asarray((x - e)[None]), target)[0][0])
        assert abs((lp - lm) / (2 * h) - g[i]) < 1e-5 * max(1.0, abs(g[i]))


def test_specs_disjoint_and_targets_normalised():
    arch = archive_specs(12)
    tests = make_test_specs(6, archive=arch)
    assert not set(arch) & set(tests)
    assert [s.split(":")[0] for s in arch[:3]] == ["cat", "gkp", "on"]
    tpl = Template()
    for s in arch + tests:
        t = target_state(tpl, s)
        assert abs(np.linalg.norm(t) - 1) < 1e-12 and len(t) == output_dim(tpl, pattern_of(s))
    cat = target_state(tpl, "cat:a=1.500:par=1:n=2,1")
    assert np.allclose(cat[::2], 0)


def test_neighbour_changes_one_parameter():
    assert neighbour("gkp:d=0.400:n=3,3") == "gkp:d=0.420:n=3,3"
    assert neighbour("cat:a=1.000:par=1:n=2,1") == "cat:a=1.050:par=1:n=2,1"


def test_shuffle_keeps_values_per_group():
    x = np.arange(SMALL.dim, dtype=float)
    y = shuffle_same_type(SMALL, x, np.random.default_rng(0))
    for prefix in ("r", "t", "amp"):
        idx = [i for i, n in enumerate(SMALL.names) if SMALL.group_of(n) == prefix]
        assert sorted(x[idx]) == sorted(y[idx])
    assert y[SMALL.names.index("out")] == x[SMALL.names.index("out")]


def test_tracker_and_first_hit():
    tr = Tracker(budget=10)
    tr.observe(np.array([[0.5, 0.4], [0.3, 0.35]]), np.zeros(2))
    assert tr.evals == 4 and tr.best_loss == 0.3
    assert first_hit(tr.curve, 0.31)["evals"] == 4
    assert first_hit(tr.curve, 0.1) is None


@pytest.mark.parametrize("arm", ARMS)
def test_arms_respect_budget(arm):
    tpl = Template(modes=3, cutoff=8, displaced=False)
    spec = "cat:a=1.000:par=0:n=1,1"
    donors = [{"spec": f"d{i}", "x": x.tolist()} for i, x in enumerate(_low(tpl, 9, 6))]
    cfg = PipelineConfig(budget=800, pool=6, audition=4, keep=2, steps0=20)
    r = run_arm(arm, tpl, pattern_of(spec), target_state(tpl, spec), cfg, seed=1, donors=donors)
    assert r["evaluations"] <= cfg.budget and r["evaluations"] >= cfg.budget - 2 * cfg.keep
    assert np.isfinite(r["best_loss"]) and len(r["best_x"]) == tpl.dim


@pytest.mark.parametrize("arm", ("cold", "library"))
def test_depth_stages_keep_the_budget_and_match_the_plain_run_until_the_commit(arm):
    tpl = Template(modes=3, cutoff=8, displaced=False)
    spec = "cat:a=1.000:par=0:n=1,1"
    donors = [{"spec": f"d{i}", "x": x.tolist()} for i, x in enumerate(_low(tpl, 9, 6))]
    base = dict(budget=1600, pool=6, audition=4, keep=4, steps0=20)
    plain = run_arm(arm, tpl, pattern_of(spec), target_state(tpl, spec), PipelineConfig(**base), seed=1, donors=donors)
    deep = run_arm(arm, tpl, pattern_of(spec), target_state(tpl, spec), PipelineConfig(**base, depth=True), seed=1,
                   donors=donors)
    m = deep["stages"]["depth"]
    assert 1600 - 4 <= deep["evaluations"] <= 1600
    assert 0.33 * 1600 - 4 <= m["commit_evals"] <= 0.33 * 1600
    assert 0.75 * 1600 - 2 <= m["solo_evals"] <= 0.75 * 1600
    assert np.isfinite(m["leader_best"]) and np.isfinite(m["copy_best"])
    # identical random stream and arithmetic until the commit
    pre = lambda r: [round(c["best_loss"], 12) for c in r["curve"] if c["evals"] < m["commit_evals"]]
    assert pre(plain) and pre(plain) == pre(deep)


def test_inspect_reports_gate_fields():
    tpl = Template(modes=3, cutoff=8, displaced=False, r_max=0.4)
    spec = "cat:a=1.000:par=0:n=1,1"
    out = inspect(tpl, _low(tpl, 2)[0], spec)
    assert out["faithful"] in (True, False)
    assert abs(out["fidelity"] - out["fidelity_reference"]) < 1e-3
    assert 0 <= out["fidelity_eta0.95"] <= 1


def test_sign_test():
    assert sign_test(0, 0) == 1.0
    assert sign_test(10, 0) < 0.01
    assert abs(sign_test(5, 5) - 1.0) < 1e-12


def test_test_specs_redraw_archive_collisions():
    tests = make_test_specs(24)
    assert not set(tests) & set(archive_specs(48))
    assert "gkp:d=0.563:n=3,3" in archive_specs(48) and tests[1].startswith("gkp:")
