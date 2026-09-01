"""Exact control and feasible-elite BIPOP-to-Adam challenger."""

from __future__ import annotations

import math

import cma
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm

from .protocol import (
    BIPOP_BATCH_SIZE,
    BIPOP_FRACTION,
    BIPOP_ITERATIONS_PER_RESTART,
    BIPOP_MAX_RESTARTS,
    BIPOP_POP_SIZE,
    LEARNING_RATE,
)


def _unit_to_unbounded(unit: np.ndarray) -> np.ndarray:
    clipped = np.clip(np.asarray(unit, dtype=np.float64), 1e-7, 1.0 - 1e-7)
    return np.log(clipped / (1.0 - clipped))


def _unbounded_to_unit(params: np.ndarray) -> np.ndarray:
    values = np.asarray(params, dtype=np.float64)
    positive = values >= 0
    result = np.empty_like(values)
    result[positive] = 1.0 / (1.0 + np.exp(-values[positive]))
    exp_values = np.exp(values[~positive])
    result[~positive] = exp_values / (1.0 + exp_values)
    return np.clip(result, 1e-7, 1.0 - 1e-7)


def _transform():
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))


class Submission48Control(OptimizationAlgorithm):
    """Behavior-identical archive20/archive60 submission-48 policy."""

    algorithm_str = "submission48_archive20_archive60"

    def __init__(self) -> None:
        self.diagnostics: dict[str, object] = {}

    def optimize(self, objective: Objective, init_params=None, random_seed=None, **_kwargs) -> None:
        _, key = self.prepare(objective, unbounded=True, random_seed=random_seed)
        transform = _transform()
        objective.warmup_value_and_grad_aux()
        preclock = int(objective.eval_count)
        objective.start_logging()
        params = jnp.asarray(
            init_params if init_params is not None else objective.random_params_unbounded(rng_key=key)
        )
        state = transform.init(params)
        best_loss, best_params = math.inf, None
        reset_index = 0
        reset_fractions = (0.20, 0.60)
        reset_events = []
        while not objective.budget_exceeded:
            progress = objective.time_elapsed / float(objective.max_time)
            if reset_index < len(reset_fractions) and progress >= reset_fractions[reset_index]:
                if best_params is not None:
                    params = jnp.asarray(np.array(best_params, copy=True))
                state = transform.init(params)
                reset_events.append(
                    {"threshold": reset_fractions[reset_index], "scored_seconds": objective.time_elapsed}
                )
                reset_index += 1
            loss, grads, aux = objective.value_and_grad_aux(params)
            value = float(np.asarray(loss))
            feasible = bool(np.asarray(aux["is_feasible"])) and math.isfinite(value)
            if feasible and value < best_loss:
                best_loss, best_params = value, np.array(params, copy=True)
            updates, state = transform.update(grads, state, params)
            params = optax.apply_updates(params, updates)
        self.diagnostics = {
            "preclock_eval_count": preclock,
            "reset_events": reset_events,
            "finite_feasible_elite": best_params is not None,
        }


class BIPOPAdam(OptimizationAlgorithm):
    """BIPOP in normalized bounded space, then clipped Adam from its feasible elite."""

    algorithm_str = "bipop25_feasible_elite_adam75"

    def __init__(self) -> None:
        self.diagnostics: dict[str, object] = {}

    @staticmethod
    def _options(pop_size: int, seed: int) -> dict[str, object]:
        return {
            "bounds": [[0.0], [1.0]],
            "popsize": pop_size,
            "CMA_active": False,
            "verbose": -9,
            "maxfevals": np.inf,
            "tolx": 1e-12,
            "tolfun": 1e-12,
            "seed": seed,
        }

    def optimize(self, objective: Objective, init_params=None, random_seed=None, **_kwargs) -> None:
        _, key = self.prepare(objective, unbounded=True, random_seed=random_seed)
        objective.warmup_vmap_value_aux(batch_size=BIPOP_BATCH_SIZE)
        objective.warmup_value_and_grad_aux()
        preclock = int(objective.eval_count)
        objective.start_logging()
        initial = np.asarray(
            init_params if init_params is not None else objective.random_params_unbounded(rng_key=key)
        )
        cutoff = BIPOP_FRACTION * float(objective.max_time)
        elite_loss, elite = math.inf, None
        fallback_loss, fallback = math.inf, initial.copy()
        large_pop, large_restarts = BIPOP_POP_SIZE, 0
        evals_large = evals_small = 0
        completed_restarts = 0
        for restart in range(BIPOP_MAX_RESTARTS + 1):
            if objective.budget_exceeded or objective.time_elapsed >= cutoff:
                break
            use_small = restart > 0 and evals_small <= evals_large
            if restart == 0:
                pop_size, sigma, mean = BIPOP_POP_SIZE, 0.3, _unbounded_to_unit(initial)
            elif use_small:
                draw = np.random.uniform()
                ratio = large_pop / BIPOP_POP_SIZE
                pop_size = max(2, int(BIPOP_POP_SIZE * ratio ** (draw * draw)))
                pop_size = min(pop_size, max(2, large_pop // 2))
                sigma = 0.3 * 10 ** (-2.0 * np.random.random())
                mean = np.random.uniform(0.0, 1.0, size=objective.n_params)
            else:
                large_restarts += 1
                large_pop = BIPOP_POP_SIZE * (2**large_restarts)
                pop_size, sigma = large_pop, 0.3
                mean = np.random.uniform(0.0, 1.0, size=objective.n_params)
            cma_seed = (int(random_seed) + restart) % (2**31 - 1) or 1
            strategy = cma.CMAEvolutionStrategy(
                mean.tolist(), sigma, self._options(pop_size, cma_seed)
            )
            before = int(objective.eval_count)
            for _ in range(BIPOP_ITERATIONS_PER_RESTART):
                if strategy.stop() or objective.budget_exceeded or objective.time_elapsed >= cutoff:
                    break
                unit = [np.clip(np.asarray(value), 0.0, 1.0) for value in strategy.ask()]
                unbounded = _unit_to_unbounded(np.stack(unit))
                losses_raw, aux = objective.vmap_value_aux(jnp.asarray(unbounded))
                losses = np.asarray(losses_raw, dtype=np.float64).reshape(-1)
                feasible = np.asarray(aux["is_feasible"], dtype=bool).reshape(-1)
                for index, value in enumerate(losses):
                    if math.isfinite(float(value)) and value < fallback_loss:
                        fallback_loss, fallback = float(value), unbounded[index].copy()
                    if feasible[index] and math.isfinite(float(value)) and value < elite_loss:
                        elite_loss, elite = float(value), unbounded[index].copy()
                strategy.tell(unit, losses.tolist())
            consumed = int(objective.eval_count) - before
            if use_small:
                evals_small += consumed
            else:
                evals_large += consumed
            completed_restarts += 1
        if not objective.budget_exceeded and objective.time_elapsed < cutoff:
            if strategy.stop():
                raise RuntimeError("final BIPOP run converged before the 25% clock boundary")
            before = int(objective.eval_count)
            while not objective.budget_exceeded and objective.time_elapsed < cutoff:
                if strategy.stop():
                    raise RuntimeError("final BIPOP run converged before the 25% clock boundary")
                unit = [np.clip(np.asarray(value), 0.0, 1.0) for value in strategy.ask()]
                unbounded = _unit_to_unbounded(np.stack(unit))
                losses_raw, aux = objective.vmap_value_aux(jnp.asarray(unbounded))
                losses = np.asarray(losses_raw, dtype=np.float64).reshape(-1)
                feasible = np.asarray(aux["is_feasible"], dtype=bool).reshape(-1)
                for index, value in enumerate(losses):
                    if math.isfinite(float(value)) and value < fallback_loss:
                        fallback_loss, fallback = float(value), unbounded[index].copy()
                    if feasible[index] and math.isfinite(float(value)) and value < elite_loss:
                        elite_loss, elite = float(value), unbounded[index].copy()
                strategy.tell(unit, losses.tolist())
            consumed = int(objective.eval_count) - before
            if use_small:
                evals_small += consumed
            else:
                evals_large += consumed
        switch_seconds = float(objective.time_elapsed)
        if elite is None:
            self.diagnostics = {
                "preclock_eval_count": preclock,
                "switch_scored_seconds": switch_seconds,
                "scheduled_switch_seconds": cutoff,
                "bipop_evaluations": evals_large + evals_small,
                "finite_feasible_elite": False,
            }
            raise RuntimeError("BIPOP produced no finite feasible elite for Adam refinement")
        params = jnp.asarray(elite)
        transform = _transform()
        state = transform.init(params)
        while not objective.budget_exceeded:
            _, grads, _ = objective.value_and_grad_aux(params)
            updates, state = transform.update(grads, state, params)
            params = optax.apply_updates(params, updates)
        self.diagnostics = {
            "preclock_eval_count": preclock,
            "switch_scored_seconds": switch_seconds,
            "scheduled_switch_seconds": cutoff,
            "bipop_evaluations": evals_large + evals_small,
            "bipop_completed_runs": completed_restarts,
            "bipop_large_evaluations": evals_large,
            "bipop_small_evaluations": evals_small,
            "finite_feasible_elite": elite is not None,
            "elite_loss_at_switch": elite_loss if elite is not None else None,
        }


def make_algorithm(arm: str) -> OptimizationAlgorithm:
    from .protocol import BIPOP_ADAM, CONTROL

    if arm == CONTROL:
        return Submission48Control()
    if arm == BIPOP_ADAM:
        return BIPOPAdam()
    raise ValueError(f"unknown EXP-070 arm: {arm}")
