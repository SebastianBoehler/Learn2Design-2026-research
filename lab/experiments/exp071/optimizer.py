"""Archive-reanchored Adam schedules for the long-horizon reset diagnostic."""

from __future__ import annotations

import math

import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm

from .protocol import CONTROL, CONTROL_RESETS, DENSE_RESET, DENSE_RESETS, LEARNING_RATE


def _transform():
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))


class ArchiveResetAdam(OptimizationAlgorithm):
    """Clipped Adam, reanchored to its feasible archive at frozen clock fractions."""

    def __init__(self, reset_thresholds: tuple[float, ...], name: str) -> None:
        self.reset_thresholds = reset_thresholds
        self.algorithm_str = name.replace("-", "_")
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
        reset_index, events = 0, []
        while not objective.budget_exceeded:
            progress = objective.time_elapsed / float(objective.max_time)
            if reset_index < len(self.reset_thresholds) and progress >= self.reset_thresholds[reset_index]:
                if best_params is None:
                    raise RuntimeError("reset threshold reached with no finite feasible archive")
                params = jnp.asarray(np.array(best_params, copy=True))
                state = transform.init(params)
                events.append(
                    {
                        "threshold": self.reset_thresholds[reset_index],
                        "scored_seconds": float(objective.time_elapsed),
                        "reanchored_finite_feasible": True,
                    }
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
            "reset_thresholds": list(self.reset_thresholds),
            "reset_events": events,
            "finite_feasible_elite": best_params is not None,
        }


class DenseArchiveReset(ArchiveResetAdam):
    def __init__(self) -> None:
        super().__init__(DENSE_RESETS, DENSE_RESET)


def make_algorithm(arm: str) -> OptimizationAlgorithm:
    if arm == CONTROL:
        return ArchiveResetAdam(CONTROL_RESETS, CONTROL)
    if arm == DENSE_RESET:
        return DenseArchiveReset()
    raise ValueError(f"unknown EXP-071 arm: {arm}")
