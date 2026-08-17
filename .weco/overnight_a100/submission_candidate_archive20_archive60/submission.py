"""Strict-clock Adam with feasible-archive reanchoring at 20% and 60%."""

from __future__ import annotations

import math

import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm


class MyAlgorithm(OptimizationAlgorithm):
    """Clipped Adam 0.2 with two archive-preserving full-state resets."""

    algorithm_str = "adam_lr02_archive20_archive60"

    def __init__(self) -> None:
        pass

    def optimize(
        self,
        objective: Objective,
        init_params=None,
        random_seed: int | None = None,
        **_kwargs,
    ) -> None:
        _, key = self.prepare(objective, unbounded=True, random_seed=random_seed)
        transform = optax.chain(optax.clip_by_global_norm(1.0), optax.adam(0.2))
        objective.warmup_value_and_grad_aux()
        objective.start_logging()

        params = (
            jnp.asarray(init_params)
            if init_params is not None
            else objective.random_params_unbounded(rng_key=key)
        )
        state = transform.init(params)
        best_loss = math.inf
        best_params = None
        reset_index = 0
        reset_fractions = (0.20, 0.60)

        while not objective.budget_exceeded:
            progress = objective.time_elapsed / float(objective.max_time)
            if reset_index < len(reset_fractions):
                threshold = reset_fractions[reset_index]
                if progress >= threshold:
                    if best_params is not None:
                        params = jnp.asarray(np.array(best_params, copy=True))
                    state = transform.init(params)
                    reset_index += 1

            loss, grads, aux = objective.value_and_grad_aux(params)
            value = float(np.asarray(loss))
            feasible = bool(np.asarray(aux["is_feasible"])) and math.isfinite(value)
            if feasible and value < best_loss:
                best_loss = value
                best_params = np.array(params, copy=True)
            updates, state = transform.update(grads, state, params)
            params = optax.apply_updates(params, updates)
