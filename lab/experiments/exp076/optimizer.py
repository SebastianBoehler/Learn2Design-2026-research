"""Byte-pinned public controls and EXP-076 optimizer adaptations."""

from __future__ import annotations

import hashlib
import importlib.util
import math
from pathlib import Path
import sys

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective, OptimizationAlgorithm

from .authority import (
    OFFICIAL_NAADAM,
    OFFICIAL_NAADAM_SHA256,
    SUBMISSION48,
    SUBMISSION48_SHA256,
)
from .population_optimizer import PopulationNAAdam
from .protocol import (
    CONTROL,
    NAADAM,
    RESET_NAADAM,
    RESET_THRESHOLDS,
    STAGE_B_POPULATION_SIZES,
)

_SUBMISSION48 = (
    SUBMISSION48,
    SUBMISSION48_SHA256,
    "MyAlgorithm",
)
_OFFICIAL_NAADAM = (
    OFFICIAL_NAADAM,
    OFFICIAL_NAADAM_SHA256,
    "NAAdamGD",
)


def _load_pinned_module(path: Path, expected_sha256: str):
    source = path.read_bytes()
    actual = hashlib.sha256(source).hexdigest()
    if actual != expected_sha256:
        raise RuntimeError(f"pinned optimizer source mismatch: path={path} expected={expected_sha256} actual={actual}")
    module_name = f"lab_exp076_pinned_{expected_sha256}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load pinned optimizer source: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _load_pinned_class(path: Path, expected_sha256: str, class_name: str) -> type:
    module = _load_pinned_module(path, expected_sha256)
    optimizer_class = getattr(module, class_name, None)
    if not isinstance(optimizer_class, type):
        raise RuntimeError(f"pinned optimizer class is missing: {class_name}")
    return optimizer_class


def _array_sha256(value: object, dtype) -> str:
    array = np.ascontiguousarray(np.asarray(value, dtype=dtype))
    return hashlib.sha256(array.tobytes()).hexdigest()


def _best_feasible(objective: Objective) -> tuple[float, np.ndarray | None]:
    losses = objective.loss_history
    feasible = objective.is_feasible_history
    params = objective.params_history
    if not (len(losses) == len(feasible) == len(params)):
        raise RuntimeError("loss, feasibility, and parameter histories must align")
    best_loss, best_params = math.inf, None
    for loss_entry, feasible_entry, params_entry in zip(losses, feasible, params, strict=True):
        value = float(np.asarray(loss_entry))
        valid = bool(np.asarray(feasible_entry)) and math.isfinite(value)
        if valid and value < best_loss:
            best_loss = value
            best_params = np.array(params_entry, copy=True)
    return best_loss, best_params


class ResetNAAdam(OptimizationAlgorithm):
    """Public NAAdam with only 20/60 feasible-archive Adam-state resets."""

    algorithm_str = "reset_naadam"

    def __init__(self) -> None:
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
        official = _load_pinned_module(_OFFICIAL_NAADAM[0], _OFFICIAL_NAADAM[1])
        obj = objective
        _, rng_key = self.prepare(obj, unbounded=True, random_seed=random_seed)
        params = init_params if init_params is not None else obj.random_params_unbounded()
        optimizer = optax.chain(optax.clip_by_global_norm(1.0), optax.adam(learning_rate, **adam_kwargs))
        state = optimizer.init(params)
        obj.warmup_value_and_grad()
        preclock = int(obj.eval_count)
        obj.start_logging()

        iteration = 0
        reset_index = 0
        reset_thresholds = RESET_THRESHOLDS
        reset_events = []
        while not obj.budget_exceeded:
            progress = obj.time_elapsed / float(obj.max_time)
            if reset_index < len(reset_thresholds) and progress >= reset_thresholds[reset_index]:
                best_loss, best_params = _best_feasible(obj)
                key_before = _array_sha256(rng_key, np.uint32)
                if best_params is not None:
                    params = jnp.asarray(best_params)
                state = optimizer.init(params)
                reset_events.append(
                    {
                        "threshold": reset_thresholds[reset_index],
                        "scored_seconds": float(obj.time_elapsed),
                        "eval_count_before_reset": int(obj.eval_count),
                        "iteration_before_reset": iteration,
                        "reanchored_chain_count": int(best_params is not None),
                        "best_feasible_loss_before_reset": (best_loss if best_params is not None else None),
                        "archive_params_sha256": (
                            _array_sha256(best_params, np.float64) if best_params is not None else None
                        ),
                        "optimizer_state_reinitialized": True,
                        "noise_key_sha256_before": key_before,
                        "noise_key_sha256_after": _array_sha256(rng_key, np.uint32),
                    }
                )
                reset_index += 1

            if noise_anneal_budget_fraction is not None:
                noise_progress = obj.budget_progress_fraction / noise_anneal_budget_fraction
            else:
                noise_progress = iteration / max(1, noise_anneal_iters)
            sigma_t = official._anneal_sigma(noise_progress, noise_std_start, noise_std_end, noise_schedule)
            _loss, grads = obj.value_and_grad(params)
            if patience is not None and obj.evals_since_improvement > patience:
                break
            updates, state = optimizer.update(grads, state, params)
            if sigma_t > 0:
                rng_key, subkey = jax.random.split(rng_key)
                noise_step = jax.random.normal(subkey, shape=params.shape) * sigma_t
                if noise_clip_norm is not None:
                    noise_step = official._clip_step_by_global_norm(noise_step, noise_clip_norm)
                if noise_cap_relative_to_update is not None and iteration >= noise_cap_start_iter:
                    noise_step = official._cap_step_relative(noise_step, updates, float(noise_cap_relative_to_update))
                if noise_injection == "update":
                    updates = updates + noise_step
            params = optax.apply_updates(params, updates)
            if sigma_t > 0 and noise_injection == "params":
                params = params + noise_step
            iteration += 1

        best_loss, best_params = _best_feasible(obj)
        self.diagnostics = {
            "preclock_eval_count": preclock,
            "population_size": 1,
            "generation_count": len(obj.loss_history),
            "evaluations_per_chain": int(obj.eval_count),
            "reset_thresholds": list(reset_thresholds),
            "reset_events": reset_events,
            "noise_schedule_reset": False,
            "reset_rng_draws": 0,
            "finite_feasible_elite": best_params is not None,
            "best_feasible_loss": best_loss if best_params is not None else None,
        }


def make_algorithm(arm: str, population_size: int = 1):
    """Construct one optimizer from the frozen EXP-076 scientific family."""
    if population_size not in (1, *STAGE_B_POPULATION_SIZES):
        raise ValueError("EXP-076 population size must be one of 1, 2, 4, or 8")
    if population_size > 1:
        if arm not in (NAADAM, RESET_NAADAM):
            raise ValueError("only a selected NAAdam family may be population-profiled")
        official = _load_pinned_module(_OFFICIAL_NAADAM[0], _OFFICIAL_NAADAM[1])
        return PopulationNAAdam(population_size, reset=arm == RESET_NAADAM, official=official)
    if arm == CONTROL:
        return _load_pinned_class(*_SUBMISSION48)()
    if arm == NAADAM:
        return _load_pinned_class(*_OFFICIAL_NAADAM)()
    if arm == RESET_NAADAM:
        return ResetNAAdam()
    raise ValueError(f"unknown EXP-076 arm: {arm}")
