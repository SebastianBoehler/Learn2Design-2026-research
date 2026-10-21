"""GraviTune optimizer baseline (fused2/gt_opt.py, gt_runner.py) on a stub Objective."""
import sys
from pathlib import Path

import numpy as np
import pytest

FUSED2 = Path(__file__).resolve().parents[2] / '.journal/day-review-20261011/fused2'
sys.path.insert(0, str(FUSED2))
jnp = pytest.importorskip('jax.numpy')
gt_opt = pytest.importorskip('gt_opt')


class StubObjective:
    """Quadratic loss with an evaluation budget; the Objective surface gt_opt uses."""

    def __init__(self, n=4, max_evals=400):
        self.n_params, self.max_evals, self.eval_count = n, max_evals, 0
        self.pool_batches, self.single_calls, self.best_params, self.time_elapsed = [], 0, None, 0.0

    def set_space_mode(self, unbounded):
        self.unbounded = unbounded

    def set_seed(self, seed):
        pass

    def warmup_value_and_grad(self):
        pass

    def warmup_vmap_value(self, batch_size=2):
        pass

    def start_logging(self):
        pass

    @property
    def budget_exceeded(self):
        return self.eval_count >= self.max_evals

    def vmap_value(self, x):
        self.pool_batches.append(np.asarray(x)); self.eval_count += len(x)
        return jnp.sum((x - 1.0) ** 2, axis=1)

    def value_and_grad(self, x):
        self.single_calls += 1; self.eval_count += 1
        return jnp.sum((x - 1.0) ** 2), 2.0 * (x - 1.0)


def test_anneal_sigma_matches_dfbench_shapes():
    assert gt_opt.anneal_sigma(0.0, 0.08, 0.0, 'exponential') == pytest.approx(0.08)
    assert gt_opt.anneal_sigma(1.0, 0.08, 0.0, 'exponential') == pytest.approx(0.08 * 1e-12 / 0.08)
    assert gt_opt.anneal_sigma(0.5, 0.2, 0.0, 'linear') == pytest.approx(0.1)
    assert gt_opt.anneal_sigma(2.0, 0.2, 0.0, 'linear') == pytest.approx(0.0)


def test_staircase_lr_off_by_default_and_counts_events():
    cfg = dict(gt_opt.BASELINE)
    assert gt_opt.staircase_lr(99999, cfg) == cfg['learning_rate']
    cfg.update(adaptive_learning_rate=True, max_iterations=300, lr_reduction_frequency=2, lr_reduction=0.5)
    assert [gt_opt.staircase_lr(i, cfg) for i in (0, 99, 100, 200, 299)] == pytest.approx([0.1, 0.1, 0.05, 0.025, 0.025])


def test_unknown_override_rejected():
    with pytest.raises(TypeError):
        gt_opt.GraviTuneAdam(learning_rte=0.1)


def test_restarts_pool_and_convergence():
    obj = StubObjective(n=4, max_evals=400)
    alg = gt_opt.GraviTuneAdam(pool_chunk=8, initial_guess_pool_size=24, convergence_iterations=30,
                               loss_improvement_threshold=1e-4)
    alg.optimize(obj, random_seed=3)
    assert obj.unbounded is True
    assert len(alg.runs) >= 2 and alg.runs[0]['stop'] == 'converged'
    assert all(b.shape == (8, 4) for b in obj.pool_batches)  # padded fixed shape
    first = np.concatenate(obj.pool_batches[:3])
    assert np.abs(first).max() <= 10.0  # U(-initialization_range, +initialization_range)
    assert alg.runs[0]['pool_evals'] == 24 and alg.runs[0]['best_loss'] < alg.runs[0]['pool_best']
    assert alg.stats['pool_evals'] + alg.stats['adam_steps'] == obj.eval_count
    assert obj.single_calls == alg.stats['adam_steps']


def test_max_iterations_and_na_adam_run():
    obj = StubObjective(n=3, max_evals=200)
    alg = gt_opt.GraviTuneAdam(pool_chunk=4, initial_guess_pool_size=8, max_iterations=40,
                               optimizer_algorithm='na_adam', noise_std_start=0.5)
    alg.optimize(obj, random_seed=1)
    assert alg.runs[0]['stop'] == 'max_iterations' and alg.runs[0]['iterations'] == 40


def test_runner_parse_set():
    import gt_runner
    assert gt_runner.parse_set(['optimizer_algorithm=na_adam', 'noise_std_start=0.64', 'noise_clip_norm=null']) == \
        dict(optimizer_algorithm='na_adam', noise_std_start=0.64, noise_clip_norm=None)
