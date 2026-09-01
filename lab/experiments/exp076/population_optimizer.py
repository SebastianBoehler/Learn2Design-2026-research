"""Independent vmapped chains for the conditional EXP-076 population profile."""

from __future__ import annotations

import hashlib
import math

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm

from .protocol import RESET_THRESHOLDS


def _array_sha256(value: object, dtype) -> str:
    array = np.ascontiguousarray(np.asarray(value, dtype=dtype))
    return hashlib.sha256(array.tobytes()).hexdigest()


def _best_feasible_per_chain(objective: Objective, population_size: int) -> tuple[np.ndarray, np.ndarray]:
    losses = objective.loss_history
    feasible = objective.is_feasible_history
    params = objective.params_history
    if not (len(losses) == len(feasible) == len(params)):
        raise RuntimeError("loss, feasibility, and parameter histories must align")
    best_losses = np.full(population_size, np.inf)
    best_params = None
    for loss_entry, feasible_entry, params_entry in zip(losses, feasible, params, strict=True):
        values = np.asarray(loss_entry, dtype=np.float64).reshape(population_size)
        valid = np.asarray(feasible_entry, dtype=bool).reshape(population_size)
        valid &= np.isfinite(values)
        candidates = np.asarray(params_entry)
        if best_params is None:
            best_params = np.full(candidates.shape, np.nan, dtype=candidates.dtype)
        improved = valid & (values < best_losses)
        best_losses[improved] = values[improved]
        best_params[improved] = candidates[improved]
    if best_params is None:
        raise RuntimeError("population run has no recorded parameter history")
    return best_losses, best_params


class PopulationNAAdam(OptimizationAlgorithm):
    """Vmapped independent NAAdam chains sharing only the explicit fork."""

    def __init__(self, population_size: int, *, reset: bool, official) -> None:
        self.population_size = population_size
        self.reset = reset
        self.official = official
        self.algorithm_str = "reset_naadam_population" if reset else "naadam_population"
        self.diagnostics: dict[str, object] = {}

    def optimize(
        self,
        objective: Objective,
        init_params=None,
        random_seed: int | None = None,
        learning_rate: float = 0.1,
        patience: int | None = None,
        noise_std_start: float = 0.3,
        noise_std_end: float = 0.0,
        noise_schedule: str = "exponential",
        noise_injection: str = "update",
        noise_clip_norm: float | None = None,
        noise_anneal_iters: int = 5000,
        noise_anneal_budget_fraction: float | None = None,
        noise_cap_relative_to_update: float | None = 0.25,
        noise_cap_start_iter: int = 500,
        **adam_kwargs,
    ) -> None:
        if init_params is None:
            raise ValueError("population NAAdam requires the explicit matched fork")
        obj = objective
        _, p1_key = self.prepare(obj, unbounded=True, random_seed=random_seed)
        params = jnp.broadcast_to(jnp.asarray(init_params), (self.population_size, len(init_params)))
        keys = jnp.stack([p1_key, *(jax.random.fold_in(p1_key, index) for index in range(1, self.population_size))])
        initial_key_hashes = [_array_sha256(key, np.uint32) for key in np.asarray(keys)]
        optimizer = optax.chain(optax.clip_by_global_norm(1.0), optax.adam(learning_rate, **adam_kwargs))
        initialize = jax.vmap(optimizer.init)
        update = jax.vmap(optimizer.update)
        state = initialize(params)
        obj.warmup_vmap_value_and_grad(batch_size=self.population_size)
        preclock = int(obj.eval_count)
        obj.start_logging()

        iteration, reset_index = 0, 0
        thresholds = RESET_THRESHOLDS if self.reset else ()
        events = []
        while not obj.budget_exceeded:
            progress = obj.time_elapsed / float(obj.max_time)
            if reset_index < len(thresholds) and progress >= thresholds[reset_index]:
                best_losses, best_params = _best_feasible_per_chain(obj, self.population_size)
                retained = np.isfinite(best_losses)
                current = np.asarray(params).copy()
                current[retained] = best_params[retained]
                params = jnp.asarray(current)
                key_before = _array_sha256(keys, np.uint32)
                state = initialize(params)
                events.append(
                    {
                        "threshold": thresholds[reset_index],
                        "scored_seconds": float(obj.time_elapsed),
                        "eval_count_before_reset": int(obj.eval_count),
                        "iteration_before_reset": iteration,
                        "reanchored_chain_count": int(retained.sum()),
                        "best_feasible_loss_before_reset": (
                            float(best_losses[retained].min()) if retained.any() else None
                        ),
                        "archive_params_sha256_by_chain": [
                            _array_sha256(best_params[index], np.float64) if retained[index] else None
                            for index in range(self.population_size)
                        ],
                        "optimizer_state_reinitialized": True,
                        "noise_key_sha256_before": key_before,
                        "noise_key_sha256_after": _array_sha256(keys, np.uint32),
                    }
                )
                reset_index += 1
            if noise_anneal_budget_fraction is not None:
                noise_progress = obj.budget_progress_fraction / noise_anneal_budget_fraction
            else:
                noise_progress = iteration / max(1, noise_anneal_iters)
            sigma_t = self.official._anneal_sigma(noise_progress, noise_std_start, noise_std_end, noise_schedule)
            _losses, grads = obj.vmap_value_and_grad(params)
            if patience is not None and obj.evals_since_improvement > patience:
                break
            updates, state = update(grads, state, params)
            if sigma_t > 0:
                splits = jax.vmap(jax.random.split)(keys)
                keys, noise_keys = splits[:, 0], splits[:, 1]
                noise = jax.vmap(lambda key: jax.random.normal(key, shape=params.shape[1:]))(noise_keys) * sigma_t
                if noise_clip_norm is not None:
                    noise = jax.vmap(self.official._clip_step_by_global_norm, in_axes=(0, None))(noise, noise_clip_norm)
                if noise_cap_relative_to_update is not None and iteration >= noise_cap_start_iter:
                    noise = jax.vmap(self.official._cap_step_relative, in_axes=(0, 0, None))(
                        noise, updates, float(noise_cap_relative_to_update)
                    )
                if noise_injection == "update":
                    updates = updates + noise
            params = optax.apply_updates(params, updates)
            if sigma_t > 0 and noise_injection == "params":
                params = params + noise
            iteration += 1

        best_losses, _best_params = _best_feasible_per_chain(obj, self.population_size)
        retained = np.isfinite(best_losses)
        self.diagnostics = {
            "preclock_eval_count": preclock,
            "population_size": self.population_size,
            "generation_count": len(obj.loss_history),
            "evaluations_per_chain": int(obj.eval_count) // self.population_size,
            "shared_explicit_fork": True,
            "chain0_preserves_p1_rng": True,
            "initial_noise_key_sha256_by_chain": initial_key_hashes,
            "reset_thresholds": list(thresholds),
            "reset_events": events,
            "noise_schedule_reset": False,
            "reset_rng_draws": 0,
            "finite_feasible_elite": bool(retained.any()),
            "per_chain_best_feasible_loss": [float(loss) if math.isfinite(loss) else None for loss in best_losses],
            "best_feasible_loss": float(best_losses[retained].min()) if retained.any() else None,
        }
