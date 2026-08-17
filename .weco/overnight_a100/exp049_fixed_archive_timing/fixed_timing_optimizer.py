"""Two identical archive resets whose second fixed time is the treatment."""

from __future__ import annotations

import math

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm

from dependency_loader import add_exp046_dependencies
from protocol import (
    FIRST_RESET_FRACTION,
    LEARNING_RATE,
    RESTORE_ATOL,
    RESTORE_RTOL,
    SECOND_FRACTIONS,
)

add_exp046_dependencies()

from state_tools import hash_array, reset_full_state


def make_transform(learning_rate: float):
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(learning_rate))


def _scalar(value) -> float:
    return float(np.asarray(value))


class FixedArchiveAdam(OptimizationAlgorithm):
    algorithm_str = "strict_clock_fixed_archive_timing_adam"

    def __init__(self, *, second_fraction: float) -> None:
        self.first_fraction = FIRST_RESET_FRACTION
        self.second_fraction = second_fraction
        self.base_hash = None
        self.trace: list[dict] = []
        self.reset_events: list[dict] = []
        self.best_feasible_loss = math.inf
        self.best_feasible_params = None
        self.best_feasible_hash = None
        self.clock_events: list[str] = []

    def _record_archive(self, loss, feasible: bool, params) -> None:
        value = _scalar(loss)
        if feasible and math.isfinite(value) and value < self.best_feasible_loss:
            self.best_feasible_loss = value
            self.best_feasible_params = np.array(params, copy=True)
            self.best_feasible_hash = hash_array(self.best_feasible_params)

    def _reset(self, transform, params, state, *, ordinal, target, observed):
        archive_loss = self.best_feasible_loss if math.isfinite(self.best_feasible_loss) else None
        archive_hash = self.best_feasible_hash
        restored = self.best_feasible_params is not None
        params_before = params
        if restored:
            params = jnp.asarray(np.array(self.best_feasible_params, copy=True))
        elif ordinal == 2:
            raise RuntimeError("second archive reset requires a finite feasible archive")
        state, state_evidence = reset_full_state(transform, params, state)
        event = {
            "ordinal": ordinal,
            "target_fraction": target,
            "observed_fraction": observed,
            "timing_action": "fixed",
            "restored_global_feasible": restored,
            "params_before_hash": hash_array(params_before),
            "params_after_hash": hash_array(params),
            "archive_loss": archive_loss,
            "archive_hash": archive_hash,
            **state_evidence,
        }
        self.reset_events.append(event)
        return params, state, event

    def _record_post(self, event, loss, feasible, params, objective, *, elapsed) -> None:
        value = _scalar(loss)
        event.update(
            {
                "first_post_reset_loss": value,
                "first_post_reset_feasible": feasible,
                "first_post_reset_params_hash": hash_array(params),
                "first_post_reset_eval_index": int(objective.eval_count),
                "first_post_reset_elapsed": elapsed,
                "first_post_reset_matches_archive": (
                    bool(
                        feasible
                        and event["archive_loss"] is not None
                        and np.isclose(
                            value,
                            event["archive_loss"],
                            rtol=RESTORE_RTOL,
                            atol=RESTORE_ATOL,
                        )
                    )
                    if event["restored_global_feasible"]
                    else None
                ),
            }
        )

    def optimize(
        self,
        objective: Objective,
        init_params=None,
        optimizer_seed=None,
        learning_rate: float = LEARNING_RATE,
        **_kwargs,
    ) -> None:
        if init_params is not None:
            raise ValueError("EXP-049 generates paired bases internally")
        if optimizer_seed is None:
            raise ValueError("optimizer_seed is required")
        transform = make_transform(learning_rate)
        self.clock_events.append("problem_independent_transform")
        objective.set_space_mode(True)
        self.clock_events.append("fixed_space_configuration")
        objective.algorithm_str = self.algorithm_str
        objective.start_logging()
        self.clock_events.append("start_logging")
        params = objective.random_params_unbounded(rng_key=jax.random.PRNGKey(optimizer_seed))
        self.clock_events.append("target_base_generation")
        self.base_hash = hash_array(params)
        state = transform.init(params)
        self.clock_events.append("target_state_initialization")

        first_done = second_done = False
        pending: list[dict] = []
        while not objective.budget_exceeded:
            progress = float(objective.time_elapsed) / float(objective.max_time)
            if not first_done and progress >= self.first_fraction:
                params, state, event = self._reset(
                    transform,
                    params,
                    state,
                    ordinal=1,
                    target=self.first_fraction,
                    observed=progress,
                )
                pending.append(event)
                first_done = True
            if not second_done and progress >= self.second_fraction:
                params, state, event = self._reset(
                    transform,
                    params,
                    state,
                    ordinal=2,
                    target=self.second_fraction,
                    observed=progress,
                )
                pending.append(event)
                second_done = True

            history_count = len(objective.is_feasible_history)
            loss, grads = objective.value_and_grad(params)
            if len(objective.is_feasible_history) == history_count:
                break
            raw_feasible = bool(np.asarray(objective.is_feasible_history[-1]).reshape(-1)[-1])
            feasible = raw_feasible and math.isfinite(_scalar(loss))
            elapsed = float(objective.time_elapsed)
            for event in pending:
                self._record_post(event, loss, feasible, params, objective, elapsed=elapsed)
            pending.clear()
            self._record_archive(loss, feasible, params)
            updates, state = transform.update(grads, state, params)
            grad_norm = _scalar(jnp.linalg.norm(jnp.ravel(grads)))
            update_norm = _scalar(jnp.linalg.norm(jnp.ravel(updates)))
            dot = _scalar(jnp.vdot(jnp.ravel(grads), jnp.ravel(updates)))
            self.trace.append(
                {
                    "eval_index": int(objective.eval_count),
                    "elapsed": elapsed,
                    "raw_loss": _scalar(loss),
                    "raw_feasible_flag": raw_feasible,
                    "feasible": feasible,
                    "best_feasible_loss": self.best_feasible_loss
                    if math.isfinite(self.best_feasible_loss)
                    else None,
                    "gradient_norm": grad_norm,
                    "clipped": grad_norm > 1.0,
                    "update_norm": update_norm,
                    "momentum_conflict": dot > 0.0,
                    "descent_alignment": -dot / (grad_norm * update_norm)
                    if grad_norm and update_norm
                    else None,
                    "archive_hash": self.best_feasible_hash,
                    "params_hash": hash_array(params),
                    "evals_per_second": int(objective.eval_count) / elapsed if elapsed else 0.0,
                }
            )
            params = optax.apply_updates(params, updates)


def make_algorithm(arm: str) -> FixedArchiveAdam:
    try:
        fraction = SECOND_FRACTIONS[arm]
    except KeyError as exc:
        raise ValueError(f"unknown EXP-049 arm: {arm}") from exc
    return FixedArchiveAdam(second_fraction=fraction)
