"""Verify future checkpointing preserves the frozen profile trajectory."""
import numpy as np
import pytest
from lab.experiments.exp085.optimizer import optimize as profile
from lab.tests.test_exp085 import Clock
from lab.parallel_optimizer import optimize


class LongClock(Clock):
    max_time = 100

    def vmap_value_and_grad_aux(self, params):
        self.eval_count += self.n
        self.time_elapsed += 20
        self.time_steps = [self.time_elapsed]
        self.budget_exceeded = self.time_elapsed >= self.max_time
        return np.sum(params ** 2, axis=1), 2 * params, {'is_feasible': [True] * self.n}


def test_checkpoints_preserve_profile_results():
    from copy import deepcopy
    checkpoints = []
    initial = np.array([[1.], [3.]])
    expected = profile(LongClock(), initial)
    actual = optimize(LongClock(), initial, lambda row: checkpoints.append(deepcopy(row)))
    for k in ('trace', 'resets', 'eval_count', 'chain_best'):
        assert actual[k] == expected[k]
    assert len(checkpoints) == 1 and checkpoints[0]['scored_seconds'] == 60
    assert len(checkpoints[0]['trace']) == 3
    assert checkpoints[0]['eval_count'] == 6


def test_persistence_failure_is_not_silenced():
    def fail(row):
        raise OSError('disk full')
    with pytest.raises(OSError, match='disk full'):
        optimize(LongClock(), np.array([[1.]]), fail)
