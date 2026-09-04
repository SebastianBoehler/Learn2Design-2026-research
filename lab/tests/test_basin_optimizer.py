import numpy as np
import optax

from lab.basin_optimizer import Chain, advance_chain


class QuadraticClock:
    time_elapsed = 0
    budget_exceeded = False

    def value_and_grad_aux(self, params):
        self.time_elapsed += 1
        return np.sum(np.asarray(params) ** 2), 2 * params, {'is_feasible': True}


def test_split_continuation_matches_uninterrupted_optimizer_state():
    transform = optax.chain(optax.clip_by_global_norm(1.), optax.adam(.2))
    initial = np.array([2., -3.])
    split = Chain(initial.copy(), transform.init(initial))
    uninterrupted = Chain(initial.copy(), transform.init(initial))
    clock = QuadraticClock()
    advance_chain(clock, transform, split, 3)
    assert split.steps == 3
    advance_chain(clock, transform, split, 8)
    advance_chain(QuadraticClock(), transform, uninterrupted, 8)
    np.testing.assert_array_equal(split.params, uninterrupted.params)
    assert split.steps == uninterrupted.steps == 8
    assert split.best_feasible_loss == uninterrupted.best_feasible_loss
