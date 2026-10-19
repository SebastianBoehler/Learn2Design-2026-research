"""CPU tests for the fused2 research knobs (run: PYTHONPATH=<differometor-fast>/src:. pytest -q test_fused2.py -s).

* defaults reproduce S2fTX: knob-level identities here; the end-to-end bitwise check against the archived
  fused/ code is test_defaults_bitwise_vs_archived_s2ftx (subprocesses, evaluation budget).
* chart: host maps equal S2fTC's methods exactly; one fused K=1 step sequence equals S2fTC's step math.
"""
import importlib.util
import json
import os
import subprocess
import sys
import types
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import differometor_fast as dff  # noqa: E402
import s2ft_base as B  # noqa: E402
from chart import Chart  # noqa: E402
from fused_kernel import bias_corrections, build_fused_step, init_state, row_bias_corrections  # noqa: E402
from s2ftx import S2fTX, commit_checks  # noqa: E402

SEED = 1491006541
ROOT = Path('/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
S2FTC = Path(os.environ.get('S2FTC_SUBMISSION', ROOT / 'run_data/day-review-20261011/crlean-s2ftc/package/submission.py'))
ARCHIVED = Path(os.environ.get('S2FTX_ARCHIVED', Path(HERE).parent / 'fused'))
PROGS = np.linspace(0.0, 1.0, 101)


def load_s2ftc():
    spec = importlib.util.spec_from_file_location('s2ftc_submission', S2FTC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def obj():
    o = dff.make_fast_objective(SEED, jit_vmaps=True, max_time=36000, verbose=0)
    o.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=B._inverse_unit_mapping)
    o.warmup_vmap_value_and_grad_aux(batch_size=2)
    o.start_logging()
    return o


@pytest.fixture(scope="module")
def ref(obj):
    """(S2fTC module, an object carrying S2fTC's ci/lb/ub, our Chart) for this problem."""
    mod = load_s2ftc()
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    b = np.asarray(obj.bounds, dtype=np.float64)
    ci = mod.mirror_tuning_index(keys)
    ns = types.SimpleNamespace(lb=b[0], ub=b[1], ci=ci[(b[0][ci] <= -90.0) & (b[1][ci] >= 90.0)])
    return mod, ns, Chart(keys, b[0], b[1])


# -- defaults ----------------------------------------------------------------------------------
def test_default_knobs_are_s2ft():
    alg = S2fTX()
    assert alg.commit_checks == B.COMMIT_CHECKS and alg.chart is None and not alg.chart_on
    assert all(alg.main_lr(p) == B.main_lr(p) for p in PROGS)
    assert all(alg.tail_lr(p) == B.tail_lr(p) for p in PROGS)
    assert alg.k_steps == 32 and alg.commit_rows_x == 4


def test_commit_start_and_lr_knobs():
    assert commit_checks(None) == B.COMMIT_CHECKS
    assert commit_checks(0.42) == (0.42, 0.48, 0.53, 0.58)  # = S2fTL
    assert commit_checks(0.25) == (0.25, 0.33, 0.38, 0.43, 0.48, 0.53, 0.58)
    alg = S2fTX(lr_final=0.02, tail_lr_end=0.002)  # explicit S2fT values: equal up to roundoff
    np.testing.assert_allclose([alg.main_lr(p) for p in PROGS], [B.main_lr(p) for p in PROGS], rtol=1e-14)
    np.testing.assert_allclose([alg.tail_lr(p) for p in PROGS], [B.tail_lr(p) for p in PROGS], rtol=1e-14)
    alg = S2fTX(lr_final=0.005, tail_lr_end=0.0005)
    assert alg.main_lr(0.0) == B.LR and abs(alg.main_lr(1.0) - 0.005) < 1e-15 and abs(alg.tail_lr(1.0) - 0.0005) < 1e-15
    assert alg.tail_lr(0.5) == alg.main_lr(B.SOLO_PROG)


def test_row_bias_corrections_match_shared():
    a1, a2 = bias_corrections(5, 4)
    r1, r2 = row_bias_corrections(np.array([5, 5, 1]), 4)
    assert r1.shape == (4, 3) and np.array_equal(r1[:, 0], a1) and np.array_equal(r2[:, 1], a2)
    assert np.array_equal(r1[:, 2], bias_corrections(1, 4)[0])


@pytest.mark.skipif(not (ARCHIVED / 's2ftx.py').exists(), reason="archived fused/ not found")
def test_defaults_bitwise_vs_archived_s2ftx(tmp_path):
    """Same seed + evaluation budget: archived S2fTX and fused2 defaults log identical histories."""
    evals = os.environ.get('FUSED2_DET_EVALS', '6000')  # commits at prog 0.38 on this seed
    env = dict(os.environ)
    outs = {}
    procs = []
    for name, code in (('old', ARCHIVED), ('new', Path(HERE))):
        outs[name] = tmp_path / f'{name}.json'
        procs.append(subprocess.Popen([sys.executable, os.path.join(HERE, 'det_run.py'), str(code), evals,
                                       str(outs[name])], env=env, stdout=subprocess.DEVNULL))
    assert all(p.wait() == 0 for p in procs)
    old, new = (json.loads(outs[k].read_text()) for k in ('old', 'new'))
    print("stats", new['stats'], "\n" + "\n".join(new['phase_log'][-4:]))
    assert old == new


def test_knobs_end_to_end_logs_exact_values(tmp_path, obj):
    """All knobs on (chart incl. kicks/transplants/wraps, early commit, LR ends): the run commits, reaches
    the fused loop, and its last logged rows are exact fresh evaluations of the logged z."""
    out = tmp_path / 'knobs.json'
    kw = dict(chart=True, commit_start=0.30, lr_final=0.01, tail_lr_end=0.001)
    subprocess.run([sys.executable, os.path.join(HERE, 'det_run.py'), HERE, os.environ.get('FUSED2_DET_EVALS', '6000'),
                    str(out), json.dumps(kw)], check=True, env=dict(os.environ), stdout=subprocess.DEVNULL)
    r = json.loads(out.read_text())
    print("stats", r['stats'], "\n" + "\n".join(l for l in r['phase_log'] if 'chart' in l or 'commit' in l or 'done' in l))
    assert any(l.startswith('tuning chart (s2ftc)') for l in r['phase_log'])
    assert r['stats']['fused_dispatches'] > 0 and r['stats']['logged_rows'] > 0
    f = jax.jit(jax.vmap(obj.value_function_aux()))
    rows = [(np.asarray(p, float), np.asarray(l, float), np.asarray(fe, bool))
            for p, l, fe in zip(r['params'], r['loss'], r['feasible'])
            if fe is not None and l is not None and np.ndim(p) == 2]
    for p, l, fe in rows[-r['stats']['logged_rows']:]:
        loss, aux = f(jnp.asarray(p))
        np.testing.assert_allclose(np.asarray(loss), l, rtol=1e-12, atol=0)
        assert np.array_equal(np.asarray(aux['is_feasible']).astype(bool), fe)
    assert abs(r['best_feasible'] - min(float(np.min(np.where(fe, l, np.inf))) for p, l, fe in rows)) == 0.0


# -- chart ---------------------------------------------------------------------------------------
def test_chart_maps_equal_s2ftc(obj, ref):
    mod, ns, ch = ref
    C = mod.LC16Cleanroom
    assert np.array_equal(ch.ci, ns.ci) and len(ch) > 0
    rng = np.random.default_rng(0)
    x = ns.lb + (ns.ub - ns.lb) * rng.random((6, len(ns.lb)))
    y = C._from_x(ns, x)
    assert np.array_equal(ch.from_x(x), y)
    assert np.array_equal(ch.to_z(y), C._to_z(ns, y))
    y2 = y.copy()
    y2[:, ch.ci] += rng.normal(0, 3.0, (6, len(ch)))  # leaves [-90, 90] for many entries
    assert np.array_equal(ch.wrap(y2.copy()), C._wrap(ns, y2.copy()))
    g = rng.normal(size=y.shape)
    assert np.array_equal(ch.grad(y, g), C._chart_grad(ns, y, g))
    # device versions: same float ops up to libm ulps
    np.testing.assert_allclose(np.asarray(ch.jnp_to_z(jnp.asarray(y))), ch.to_z(y), rtol=1e-13, atol=1e-13)
    np.testing.assert_allclose(np.asarray(ch.jnp_grad(jnp.asarray(y), jnp.asarray(g))), ch.grad(y, g), rtol=1e-12)
    np.testing.assert_allclose(np.asarray(ch.jnp_wrap(jnp.asarray(y2))), ch.wrap(y2.copy()), rtol=1e-12, atol=1e-12)


def s2ftc_reference(obj, mod, ns, y0, lrs):
    """S2fTC post-commit step math: grad at _to_z(y), chain rule, Adam, z = _wrap(z - lr * step)."""
    C = mod.LC16Cleanroom
    y, best, best_y = y0.copy(), np.full(len(y0), np.inf), y0.copy()
    m, v, traj = np.zeros_like(y), np.zeros_like(y), []
    for j, lr in enumerate(lrs):
        loss, grads, aux = obj.vmap_value_and_grad_aux(jnp.asarray(C._to_z(ns, y)))
        mer = mod.merit(np.asarray(loss), np.asarray(aux["is_feasible"]).astype(bool), np.asarray(aux["penalty"]))
        better = mer < best
        best[better], best_y[better] = mer[better], y[better]
        g = C._chart_grad(ns, y, np.asarray(grads, dtype=np.float64))
        m, v, step = mod.adam_direction(m, v, mod.sanitize_grad(g), j + 1)
        y = C._wrap(ns, y - np.asarray(lr)[:, None] * step)
        traj.append(y.copy())
    return np.array(traj), best, best_y


def test_chart_k1_matches_s2ftc(obj, ref):
    mod, ns, ch = ref
    rng = np.random.default_rng(7)
    x = ns.lb + (ns.ub - ns.lb) * rng.random((2, len(ns.lb)))
    x[:, ch.ci[:6]] = np.array([89.9999, -89.9999, 0.0, 1e-8, 180.0 - 1e-6, -270.0])  # wraps, resonances
    y0 = ch.from_x(x)
    n = 12
    lrs = [np.array([B.main_lr(p), B.tail_lr(p)]) for p in np.linspace(0.70, 0.80, n)]
    traj_ref, best_r, by_r = s2ftc_reference(obj, mod, ns, y0, lrs)
    fused = build_fused_step(obj.value_function_aux(), ch)
    st, traj = init_state(y0, np.full(2, np.inf), y0), []
    for j in range(n):
        st = tuple(np.asarray(a) for a in fused(st, lrs[j], *bias_corrections(j + 1, 1)))
        traj.append(st[0])
    traj = np.array(traj)
    dz = np.max(np.abs(traj - traj_ref) / np.maximum(1.0, np.abs(traj_ref)))
    dt = np.max(np.abs(ch.to_z(traj[-1]) - ch.to_z(traj_ref[-1])))
    print(f"chart K=1 vs S2fTC: max rel |dy| over {n} steps = {dz:.3e}, |dz| at end {dt:.3e}; "
          f"best {best_r} vs {st[3]}")
    wraps = int(np.sum(np.abs(np.diff(np.concatenate([y0[None], traj_ref])[:, :, ch.ci], axis=0)) > 1.0))
    print(f"wrap events in the reference trajectory: {wraps}")
    assert wraps > 0  # the wrap path is exercised
    assert dz <= 1e-11 and dt <= 1e-10
    np.testing.assert_allclose(st[3], best_r, rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(st[4], by_r, rtol=1e-11, atol=1e-12)
