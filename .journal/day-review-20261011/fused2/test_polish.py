"""CPU tests for the polish runner (run: PYTHONPATH=<differometor-fast>/src:. pytest -q test_polish.py -s).

test_designs.jsonl holds the two S2fTX CPU-test endpoints of topology 1491006541 (fused/runs/{e2e,smoke})
plus one row of another topology that must be ignored. POLISH_TEST_BUDGET sets the budget (s).
"""
import json
import os
import subprocess
import sys

import jax
import jax.numpy as jnp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import differometor_fast as dff  # noqa: E402
import s2ft_base as B  # noqa: E402
from polish import Polish, distinct_top  # noqa: E402
from polish_runner import load_designs  # noqa: E402

SEED = 1491006541
DESIGNS = os.path.join(HERE, 'test_designs.jsonl')
BUDGET = float(os.environ.get('POLISH_TEST_BUDGET', 60))
SAVE = dict(save_batched_params_history=True, save=['is_feasible', 'batched_loss', 'batched_is_feasible'])


def test_distinct_top():
    u = np.array([[0.5, 0.5], [0.51, 0.5], [0.9, 0.1], [0.2, 0.2]])
    assert distinct_top(np.array([0.0, -1.0, 2.0, np.inf]), u, 8, 0.05) == [1, 2]
    assert distinct_top(np.array([0.0, -1.0, 2.0, 3.0]), u, 2, 0.05) == [1, 2]


def test_polish_chart_logs_exact_values():
    rows = load_designs(DESIGNS, SEED)
    assert len(rows) == 2
    o = dff.make_fast_objective(SEED, jit_vmaps=True, max_time=BUDGET, verbose=0, **SAVE)
    alg = Polish([r['best_bounded'] for r in rows], k_steps=4, max_starts=2, children=3, child_steps=16, chart=True,
                 lr_start=0.02, lr_end=0.002)
    calls, orig = [], o.log_evaluation

    def spy(**kw):
        calls.append({k: np.asarray(x) if k != "aux" else {a: np.asarray(b) for a, b in x.items()}
                      for k, x in kw.items()})
        return orig(**kw)

    o.log_evaluation = spy
    alg.optimize(o, random_seed=1)
    print("\n".join(alg.phase_log), "\nstats", alg.stats, "\nstart_best", alg.start_best, "calls", len(calls))
    assert alg.start_best is not None and calls and len(alg.chart) > 0
    best_in = min(r['best'] for r in rows)
    print("start_best - recorded best", alg.start_best - best_in)
    assert abs(alg.start_best - best_in) < 1e-6  # the known design re-evaluates to its recorded value (import)
    assert alg.best_feasible <= alg.start_best
    assert sum(alg.stats["spawned"].values()) >= 3 and alg.stats["fused_dispatches"] > 0
    fresh = jax.jit(jax.vmap(o.value_function_aux()))
    for c in calls:  # every logged value is an exact evaluation of the logged params
        loss, aux = fresh(jnp.asarray(c["params"]))
        assert c["aux"]["is_feasible"].all() and np.asarray(aux["is_feasible"]).all()
        np.testing.assert_allclose(np.asarray(loss), c["loss"], rtol=1e-12, atol=0)
    assert abs(alg.best_feasible - min(float(c["loss"].min()) for c in calls)) == 0.0


def test_polish_runner_result_schema(tmp_path):
    out = tmp_path / 'polish-run'
    cmd = [sys.executable, os.path.join(HERE, 'polish_runner.py'), '--topology-seed', str(SEED), '--designs', DESIGNS,
           '--budget', str(BUDGET), '--out', str(out), '--k-steps', '4', '--children', '2', '--child-steps', '16',
           '--max-starts', '2']
    subprocess.run(cmd, check=True, env=dict(os.environ), stdout=subprocess.DEVNULL)
    res = json.loads((out / 'result.json').read_text())
    for key in ('task', 'topology_seed', 'optimizer_seed', 'best', 'curve', 'phase_log', 'eval_count', 'status',
                'best_bounded', 'evals_per_second', 'core', 's2ftx', 'evaluations_total', 'start_best', 'polish'):
        assert key in res, key
    assert res['status'] == 'success' and res['optimizer'] == 'polish'
    assert res['best'] <= res['start_best'] and res['curve'][0][1] == res['start_best']
    assert res['polish']['n_designs'] == 2 and res['polish']['n_starts'] == 2
    assert abs(res['start_best'] - res['polish']['input_best'][0]) < 1e-6
    print({k: res[k] for k in ('best', 'start_best', 'eval_count', 'evaluations_total')}, res['s2ftx'])
