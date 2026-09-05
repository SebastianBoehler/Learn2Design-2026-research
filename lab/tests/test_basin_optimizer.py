import numpy as np
import optax

from lab.basin_optimizer import Chain, advance_chain


class QuadraticClock:
    eval_count = 0
    time_elapsed = 0
    budget_exceeded = False

    def value_and_grad_aux(self, params):
        self.eval_count += 1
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


def test_four_screens_share_one_clock_and_only_selected_chain_continues():
    import jax
    from lab.basin_optimizer import run_four_chains

    class ScreenClock(QuadraticClock):
        max_time = 3600
        bounds = np.array([[0.], [10.]])
        eval_count = 0
        logging = False
        warmups = 0

        def set_space_mode(self, unbounded):
            assert unbounded is True

        def warmup_value_and_grad_aux(self):
            assert not self.logging and self.eval_count == 0
            self.warmups += 1

        def start_logging(self):
            assert self.warmups == 1
            self.logging = True

        def value_and_grad_aux(self, params):
            assert self.logging
            self.time_elapsed += 119
            return super().value_and_grad_aux(params)

    objective = ScreenClock()
    with jax.enable_x64(True):
        result = run_four_chains(objective, [[1.], [2.], [3.], [4.]])
    assert objective.eval_count == 30
    assert result['scored_seconds'] == 3600
    assert [row['steps'] for row in result['screening']] == [4, 4, 4, 4]
    selected = result['selection']['selected_chain']
    assert result['final_chains'][selected]['steps'] == 18
    assert all(row['steps'] == 4 for i, row in enumerate(result['final_chains']) if i != selected)


def test_expiry_between_check_and_call_does_not_update_chain():
    class ExpiringClock(QuadraticClock):
        def value_and_grad_aux(self, params):
            self.budget_exceeded = True
            return float('nan'), np.full_like(params, np.nan), {'is_feasible': False}

    transform = optax.adam(.2)
    initial = np.array([2.])
    chain = Chain(initial.copy(), transform.init(initial))
    state = chain.optimizer_state
    advance_chain(ExpiringClock(), transform, chain, 10)
    assert chain.steps == 0 and chain.optimizer_state is state
    assert chain.best_feasible_loss is None
    np.testing.assert_array_equal(chain.params, initial)
