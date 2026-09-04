"""Logged Adam and guarded BFGS phases for EXP-082."""

from __future__ import annotations

from dataclasses import dataclass
import math

import jax.numpy as jnp
import numpy as np
import optax
from scipy.optimize import minimize

from . import protocol
from .common import finite_feasible, tree_is_finite


@dataclass
class Incumbent:
    loss: float
    params: np.ndarray

    def consider(self, loss: object, params: object, feasible: object) -> bool:
        value, valid = finite_feasible(loss, feasible)
        if not valid or value >= self.loss:
            return False
        self.loss = value
        self.params = np.asarray(params, dtype=np.float64).copy()
        return True


class RelayComplete(RuntimeError):
    """Internal boundary for a completed scored relay phase."""


def _transform():
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(0.2))


def _evaluate(objective, params, incumbent: Incumbent):
    before = int(objective.eval_count)
    loss, grads, aux = objective.value_and_grad_aux(jnp.asarray(params))
    after = int(objective.eval_count)
    if after == before and objective.budget_exceeded:
        return None
    if after != before + 1:
        raise RuntimeError("Objective must record exactly one evaluation")
    if not tree_is_finite(grads):
        raise RuntimeError("non-finite gradient")
    incumbent.consider(loss, params, aux["is_feasible"])
    return loss, grads


def _adam_until(objective, params, incumbent: Incumbent, stop_seconds: float | None = None) -> None:
    transform = _transform()
    state = transform.init(jnp.asarray(params))
    while not objective.budget_exceeded:
        if stop_seconds is not None and float(objective.time_elapsed) >= stop_seconds:
            return
        evaluated = _evaluate(objective, params, incumbent)
        if evaluated is None:
            return
        _, grads = evaluated
        updates, state = transform.update(grads, state, jnp.asarray(params))
        params = optax.apply_updates(jnp.asarray(params), updates)


class BFGSAdapter:
    """One-call SciPy adapter using only logged, post-clock Objective APIs."""

    def __init__(self, objective, incumbent: Incumbent, stop_seconds: float) -> None:
        self.objective = objective
        self.incumbent = incumbent
        self.stop_seconds = stop_seconds
        self.eval_count = 0
        self.start_best = incumbent.loss

    def __call__(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        if self.objective.budget_exceeded or float(self.objective.time_elapsed) >= self.stop_seconds:
            raise RelayComplete
        params = np.asarray(x, dtype=np.float64)
        evaluated = _evaluate(self.objective, params, self.incumbent)
        if evaluated is None:
            raise RelayComplete
        loss, grads = evaluated
        self.eval_count += 1
        value = float(np.asarray(loss))
        gradient = np.asarray(grads, dtype=np.float64)
        if not math.isfinite(value):
            value = 1e10
        if not np.isfinite(gradient).all():
            gradient = np.where(np.isfinite(gradient), gradient, 0.0)
        return value, gradient

    @property
    def made_new_best(self) -> bool:
        return self.incumbent.loss < self.start_best


def _bfgs_phase(objective, incumbent: Incumbent, seconds: int) -> dict:
    started = float(objective.time_elapsed)
    adapter = BFGSAdapter(objective, incumbent, min(float(objective.max_time), started + seconds))
    result = None
    try:
        result = minimize(
            adapter,
            incumbent.params.copy(),
            method="BFGS",
            jac=True,
            options={"gtol": 1e-6, "maxiter": 200},
        )
    except RelayComplete:
        pass
    return {
        "relay_eval_count": adapter.eval_count,
        "relay_scored_seconds": float(objective.time_elapsed) - started,
        "relay_start_best_feasible_loss": adapter.start_best,
        "relay_best_feasible_loss": incumbent.loss,
        "relay_new_feasible_best": adapter.made_new_best,
        "scipy_success": bool(result.success) if result is not None else None,
        "scipy_status": int(result.status) if result is not None else None,
        "scipy_iterations": int(result.nit) if result is not None else None,
        "scipy_message": str(result.message) if result is not None else "relay_clock_reached",
    }


def run_adam_tail(objective, archive_params: np.ndarray, archive_loss: float) -> dict:
    objective.warmup_value_and_grad_aux()
    objective.start_logging()
    incumbent = Incumbent(archive_loss, archive_params.copy())
    _adam_until(objective, archive_params.copy(), incumbent)
    return {"best_feasible_loss": incumbent.loss}


def run_relay_tail(objective, archive_params: np.ndarray, archive_loss: float) -> dict:
    objective.warmup_value_and_grad_aux()
    objective.start_logging()
    incumbent = Incumbent(archive_loss, archive_params.copy())
    relay = _bfgs_phase(objective, incumbent, protocol.RELAY_SECONDS)
    if not objective.budget_exceeded:
        _adam_until(objective, incumbent.params.copy(), incumbent)
    return {"best_feasible_loss": incumbent.loss, **relay}


def run_full_relay(objective, initial: np.ndarray) -> dict:
    objective.warmup_value_and_grad_aux()
    objective.start_logging()
    incumbent = Incumbent(math.inf, initial.copy())
    params = jnp.asarray(initial)
    transform = _transform()
    state = transform.init(params)
    reset_index = 0
    resets = (0.20, 0.60)
    relay_start = protocol.FULL_RELAY_START_FRACTION * protocol.FULL_SECONDS
    while not objective.budget_exceeded and float(objective.time_elapsed) < relay_start:
        progress = float(objective.time_elapsed) / protocol.FULL_SECONDS
        if reset_index < len(resets) and progress >= resets[reset_index]:
            if math.isfinite(incumbent.loss):
                params = jnp.asarray(incumbent.params)
            state = transform.init(params)
            reset_index += 1
        evaluated = _evaluate(objective, params, incumbent)
        if evaluated is None:
            break
        _, grads = evaluated
        updates, state = transform.update(grads, state, params)
        params = optax.apply_updates(params, updates)
    if not math.isfinite(incumbent.loss):
        raise RuntimeError("full relay reached its switch without a finite feasible archive")
    relay = _bfgs_phase(objective, incumbent, protocol.FULL_RELAY_SECONDS)
    if not objective.budget_exceeded:
        _adam_until(objective, incumbent.params.copy(), incumbent)
    return {"best_feasible_loss": incumbent.loss, **relay}
