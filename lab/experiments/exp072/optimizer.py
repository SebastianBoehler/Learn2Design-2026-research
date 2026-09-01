"""Exact single-chain control and true-vmapped Adam portfolios for EXP-072."""

from __future__ import annotations

import math

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm

from . import protocol


def _transform():
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(protocol.LEARNING_RATE))


class Submission48Control(OptimizationAlgorithm):
    """Behavior-identical archive20/archive60 clipped-Adam control."""

    algorithm_str = "submission48_archive20_archive60"
    population_size = 1
    dynamic_restarts = False

    def __init__(self) -> None:
        self.diagnostics: dict[str, object] = {}

    def optimize(self, objective: Objective, init_params=None, random_seed=None, **_kwargs) -> None:
        _, key = self.prepare(objective, unbounded=True, random_seed=random_seed)
        transform = _transform()
        objective.warmup_value_and_grad_aux()
        preclock = int(objective.eval_count)
        objective.start_logging()
        params = jnp.asarray(init_params if init_params is not None else objective.random_params_unbounded(rng_key=key))
        state = transform.init(params)
        best_loss, best_params = math.inf, None
        reset_index, events = 0, []
        while not objective.budget_exceeded:
            progress = objective.time_elapsed / float(objective.max_time)
            if reset_index < len(protocol.RESET_THRESHOLDS) and progress >= protocol.RESET_THRESHOLDS[reset_index]:
                if best_params is not None:
                    params = jnp.asarray(np.array(best_params, copy=True))
                state = transform.init(params)
                events.append(
                    {
                        "threshold": protocol.RESET_THRESHOLDS[reset_index],
                        "scored_seconds": float(objective.time_elapsed),
                        "reanchored_chain_count": int(best_params is not None),
                    }
                )
                reset_index += 1
            loss, grads, aux = objective.value_and_grad_aux(params)
            value = float(np.asarray(loss))
            if bool(np.asarray(aux["is_feasible"])) and math.isfinite(value) and value < best_loss:
                best_loss, best_params = value, np.array(params, copy=True)
            updates, state = transform.update(grads, state, params)
            params = optax.apply_updates(params, updates)
        self.diagnostics = {
            "preclock_eval_count": preclock,
            "population_size": self.population_size,
            "reset_thresholds": list(protocol.RESET_THRESHOLDS),
            "reset_events": events,
            "restart_events": [],
            "finite_feasible_elite": best_params is not None,
            "best_feasible_loss": best_loss if best_params is not None else None,
        }


class ParallelArchiveAdam(OptimizationAlgorithm):
    """Eight independent Adam chains evaluated in one vmapped objective call."""

    population_size = protocol.POPULATION_SIZE

    def __init__(self, *, dynamic_restarts: bool) -> None:
        self.dynamic_restarts = dynamic_restarts
        self.algorithm_str = (protocol.PARALLEL_RESTART if dynamic_restarts else protocol.PARALLEL).replace("-", "_")
        self.diagnostics: dict[str, object] = {}

    @staticmethod
    def _adam_step(params, grads, first, second, steps):
        norms = jnp.linalg.norm(grads, axis=1, keepdims=True)
        clipped = grads * jnp.minimum(1.0, 1.0 / jnp.maximum(norms, 1e-12))
        first = 0.9 * first + 0.1 * clipped
        second = 0.999 * second + 0.001 * jnp.square(clipped)
        steps = steps + 1
        exponent = steps[:, None]
        first_hat = first / (1.0 - jnp.power(0.9, exponent))
        second_hat = second / (1.0 - jnp.power(0.999, exponent))
        params = params - protocol.LEARNING_RATE * first_hat / (jnp.sqrt(second_hat) + 1e-8)
        return params, first, second, steps

    def _initial_population(self, objective: Objective, init_params, key):
        key, sample_key = jax.random.split(key)
        if init_params is None:
            return jnp.asarray(objective.random_params_unbounded(self.population_size, rng_key=sample_key)), key
        extras = objective.random_params_unbounded(self.population_size - 1, rng_key=sample_key)
        return jnp.concatenate((jnp.asarray(init_params)[None, :], jnp.asarray(extras)), axis=0), key

    def optimize(self, objective: Objective, init_params=None, random_seed=None, **_kwargs) -> None:
        _, key = self.prepare(objective, unbounded=True, random_seed=random_seed)
        objective.warmup_vmap_value_and_grad_aux(batch_size=self.population_size)
        preclock = int(objective.eval_count)
        objective.start_logging()
        params, key = self._initial_population(objective, init_params, key)
        first, second = jnp.zeros_like(params), jnp.zeros_like(params)
        steps = jnp.zeros(self.population_size, dtype=jnp.int32)
        best_losses = np.full(self.population_size, np.inf)
        best_params = np.full(np.asarray(params).shape, np.nan)
        global_loss, global_params = math.inf, None
        last_improvement = np.zeros(self.population_size)
        restart_counts = np.zeros(self.population_size, dtype=np.int64)
        reset_index, reset_events, restart_events = 0, [], []
        stall_seconds = protocol.STALL_FRACTION * float(objective.max_time)

        while not objective.budget_exceeded:
            elapsed = float(objective.time_elapsed)
            progress = elapsed / float(objective.max_time)
            if reset_index < len(protocol.RESET_THRESHOLDS) and progress >= protocol.RESET_THRESHOLDS[reset_index]:
                feasible = np.isfinite(best_losses)
                if not feasible.any():
                    raise RuntimeError("reset threshold reached with no finite feasible archive")
                current = np.asarray(params).copy()
                current[feasible] = best_params[feasible]
                params = jnp.asarray(current)
                mask = jnp.asarray(feasible)[:, None]
                first, second = jnp.where(mask, 0.0, first), jnp.where(mask, 0.0, second)
                steps = jnp.where(jnp.asarray(feasible), 0, steps)
                last_improvement[feasible] = elapsed
                reset_events.append(
                    {
                        "threshold": protocol.RESET_THRESHOLDS[reset_index],
                        "scored_seconds": elapsed,
                        "reanchored_chain_count": int(feasible.sum()),
                    }
                )
                reset_index += 1
            if self.dynamic_restarts and global_params is not None:
                stalled = np.flatnonzero(elapsed - last_improvement >= stall_seconds)
                if stalled.size:
                    key, fresh_key, noise_key = jax.random.split(key, 3)
                    fresh = np.asarray(objective.random_params_unbounded(self.population_size, rng_key=fresh_key))
                    noise = np.asarray(jax.random.normal(noise_key, params.shape))
                    radius = 0.35 * max(0.1, 1.0 - progress)
                    current = np.asarray(params).copy()
                    kinds = []
                    for chain in stalled:
                        if (restart_counts[chain] + chain) % 2 == 0:
                            current[chain], kind = fresh[chain], "fresh"
                        else:
                            current[chain], kind = global_params + radius * noise[chain], "elite_perturbation"
                        kinds.append(kind)
                        restart_counts[chain] += 1
                    params = jnp.asarray(current)
                    mask = np.zeros(self.population_size, dtype=bool)
                    mask[stalled] = True
                    first = jnp.where(jnp.asarray(mask)[:, None], 0.0, first)
                    second = jnp.where(jnp.asarray(mask)[:, None], 0.0, second)
                    steps = jnp.where(jnp.asarray(mask), 0, steps)
                    best_losses[stalled], best_params[stalled] = np.inf, np.nan
                    last_improvement[stalled] = elapsed
                    restart_events.append(
                        {
                            "scored_seconds": elapsed,
                            "chain_indices": stalled.tolist(),
                            "kinds": kinds,
                            "elite_perturbation_radius": radius,
                        }
                    )

            losses_raw, grads, aux = objective.vmap_value_and_grad_aux(params)
            losses = np.asarray(losses_raw, dtype=np.float64).reshape(-1)
            feasible = np.asarray(aux["is_feasible"], dtype=bool).reshape(-1) & np.isfinite(losses)
            improved = feasible & (losses < best_losses)
            current_params = np.asarray(params)
            best_losses[improved], best_params[improved] = losses[improved], current_params[improved]
            last_improvement[improved] = float(objective.time_elapsed)
            if feasible.any():
                index = int(np.argmin(np.where(feasible, losses, np.inf)))
                if losses[index] < global_loss:
                    global_loss, global_params = float(losses[index]), current_params[index].copy()
            params, first, second, steps = self._adam_step(params, grads, first, second, steps)

        self.diagnostics = {
            "preclock_eval_count": preclock,
            "population_size": self.population_size,
            "reset_thresholds": list(protocol.RESET_THRESHOLDS),
            "reset_events": reset_events,
            "restart_events": restart_events,
            "per_chain_restart_counts": restart_counts.tolist(),
            "finite_feasible_elite": global_params is not None,
            "best_feasible_loss": global_loss if global_params is not None else None,
        }


def make_algorithm(arm: str) -> OptimizationAlgorithm:
    if arm == protocol.CONTROL:
        return Submission48Control()
    if arm == protocol.PARALLEL:
        return ParallelArchiveAdam(dynamic_restarts=False)
    if arm == protocol.PARALLEL_RESTART:
        return ParallelArchiveAdam(dynamic_restarts=True)
    raise ValueError(f"unknown EXP-072 arm: {arm}")
