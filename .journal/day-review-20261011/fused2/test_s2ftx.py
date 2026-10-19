"""CPU correctness tests for S2fTX (run: PYTHONPATH=<differometor-fast>/src:. pytest -q test_s2ftx.py -s)."""
import os
import sys

import jax
import jax.numpy as jnp
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import differometor_fast as dff  # noqa: E402
import s2ft_base as B  # noqa: E402
from fused_kernel import bias_corrections, build_fused_step, init_state  # noqa: E402
from s2ftx import S2fTX  # noqa: E402

SEED = 1491006541
SAVE = dict(save_batched_params_history=True, save=['is_feasible', 'batched_loss', 'batched_is_feasible'])


@pytest.fixture(scope="module")
def obj():
    o = dff.make_fast_objective(SEED, jit_vmaps=True, max_time=36000, verbose=0, **SAVE)
    o.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=B._inverse_unit_mapping)
    o.warmup_vmap_value_and_grad_aux(batch_size=2)
    o.start_logging()
    return o


def s2ft_reference(obj, z0, lrs):
    """S2fT post-commit step math (s2ft_base._main_loop after commit, t restarted)."""
    z, best, best_z = z0.copy(), np.full(len(z0), np.inf), z0.copy()
    m, v, traj = np.zeros_like(z), np.zeros_like(z), []
    for j, lr in enumerate(lrs):
        loss, grads, aux = obj.vmap_value_and_grad_aux(jnp.asarray(z))
        mer = B.merit(np.asarray(loss), np.asarray(aux["is_feasible"]).astype(bool), np.asarray(aux["penalty"]))
        better = mer < best
        best[better], best_z[better] = mer[better], z[better]
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(np.asarray(grads, dtype=np.float64)), j + 1)
        z = z - np.asarray(lr)[:, None] * step
        traj.append(z.copy())
    return np.array(traj), best, best_z


def start_rows(obj, rows=2):
    return np.random.default_rng(7).normal(0.0, 1.5, (rows, len(obj.optimization_pairs)))


def test_k1_matches_s2ft(obj):
    z0, n = start_rows(obj), 12
    progs = np.linspace(0.70, 0.80, n)  # crosses SOLO_PROG: row 1 behaves as the annealing clone after it
    lrs = [np.array([B.main_lr(p), B.tail_lr(p) if p >= B.SOLO_PROG else B.main_lr(p)]) for p in progs]
    ref, best_r, bz_r = s2ft_reference(obj, z0, lrs)
    fused = build_fused_step(obj.value_function_aux())
    st, traj = init_state(z0, np.full(2, np.inf), z0), []
    for j in range(n):
        st = tuple(np.asarray(a) for a in fused(st, lrs[j], *bias_corrections(j + 1, 1)))
        traj.append(st[0])
    dz = np.max(np.abs(np.array(traj) - ref))
    print(f"K=1 vs S2fT: max |dz| over {n} steps = {dz:.3e}; best {best_r} vs {st[3]}")
    assert dz <= 1e-12
    np.testing.assert_allclose(st[3], best_r, rtol=0, atol=1e-12)
    np.testing.assert_allclose(st[4], bz_r, rtol=0, atol=1e-12)


def test_k_scan_matches_k1(obj):
    z0, n = start_rows(obj), 8
    lr = np.array([B.main_lr(0.5), B.tail_lr(0.9)])
    ref, _, _ = s2ft_reference(obj, z0, [lr] * n)
    fused = build_fused_step(obj.value_function_aux())
    st = fused(init_state(z0, np.full(2, np.inf), z0), lr, *bias_corrections(1, n))
    dz = np.max(np.abs(np.asarray(st[0]) - ref[-1]))
    print(f"K={n} single dispatch vs S2fT: max |dz| = {dz:.3e}, max |z| = {np.abs(ref[-1]).max():.2f}")
    assert dz <= 1e-10  # scan-body compilation reorders float ops; growth with K is roundoff only


def test_short_run_logs_official_values():
    o = dff.make_fast_objective(SEED, jit_vmaps=True, max_time=float(os.environ.get("S2FTX_TEST_BUDGET", 300)),
                                verbose=0, **SAVE)
    alg = S2fTX(k_steps=8, commit_rows_x=2)
    alg.library_cap, alg.rungs = 32, ((512, 4), (40, 4), (32, 4))
    calls, orig = [], o.log_evaluation

    def spy(**kw):
        calls.append({k: np.asarray(x) if k != "aux" else {a: np.asarray(b) for a, b in x.items()}
                      for k, x in kw.items()})
        return orig(**kw)

    o.log_evaluation = spy
    alg.optimize(o, random_seed=3)
    print("\n".join(alg.phase_log), "\nstats", alg.stats, "\nlog_evaluation calls", len(calls))
    assert alg.stats["precommit_steps"] > 0
    if alg.stats["fused_dispatches"] == 0:
        pytest.skip("no lineage locked in the short run; fused loop not reached")
    assert calls, "fused loop improved nothing"
    fresh = jax.jit(jax.vmap(o.value_function_aux()))
    for c in calls:
        loss, aux = fresh(jnp.asarray(c["params"]))
        assert c["aux"]["is_feasible"].all() and np.asarray(aux["is_feasible"]).all()
        np.testing.assert_allclose(np.asarray(loss), c["loss"], rtol=1e-12, atol=0)  # batch-size roundoff only
    assert alg.best_feasible <= min(float(c["loss"].min()) for c in calls)
