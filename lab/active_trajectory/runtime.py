"""Strict-clock Adam execution with archive-safe macro-actions."""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
import jax
import jax.numpy as jnp
import numpy as np
import optax

from .checkpoint import RuntimeCheckpoint
from .metrics import build_runtime_features
from .protocol import (
    ARCHIVE_RESET,
    CONTINUE,
    RESET_CURRENT,
    ROLE_PRIOR_RESCUE,
    Trajectory,
    validate_trajectory,
)
from .timing import atomic_boundary_evidence


LEARNING_RATE = 0.2

@dataclass(frozen=True)
class ActionWindowResult:
    checkpoint: RuntimeCheckpoint
    trace: tuple[dict[str, object], ...]
    fallback_reason: str | None
    exploration_fraction: float
    decisions: tuple[dict[str, object], ...] = ()
    exploration_boundary: dict[str, float] | None = None


def make_transform() -> optax.GradientTransformation:
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))


def _finite_tree(value: object) -> bool:
    return all(np.isfinite(np.asarray(leaf)).all() for leaf in jax.tree.leaves(value))


def _evaluate(objective: object, params: object) -> tuple[float, object, bool] | None:
    before = len(objective.loss_history)
    loss, grad = objective.value_and_grad(params)
    if len(objective.loss_history) == before:
        return None
    value = float(np.asarray(loss))
    feasible = bool(np.asarray(objective.is_feasible_history[-1]).reshape(-1)[-1])
    return value, grad, feasible


def _run_until(
    objective: object,
    checkpoint: RuntimeCheckpoint,
    *,
    target_seconds: float,
    total_scored_seconds: float,
    global_offset_seconds: float,
) -> tuple[RuntimeCheckpoint, list[dict[str, object]]]:
    transform = make_transform()
    params, state = checkpoint.params, checkpoint.optimizer_state
    archive_params, archive_loss = checkpoint.archive_params, float(checkpoint.archive_loss)
    prior_archive_loss = archive_loss
    best_history: list[float] = []
    feasible_history: list[bool] = []
    trace: list[dict[str, object]] = []
    last = checkpoint
    initial_objective_eval_count = int(objective.eval_count)
    while not objective.budget_exceeded and float(objective.time_elapsed) < target_seconds:
        evaluation_started = float(objective.time_elapsed)
        evaluated = _evaluate(objective, params)
        if evaluated is None:
            break
        loss, grad, feasible = evaluated
        finite_feasible = feasible and math.isfinite(loss)
        if finite_feasible and loss < archive_loss:
            archive_loss, archive_params = loss, jnp.asarray(params)
        best_history.append(archive_loss)
        feasible_history.append(finite_feasible)
        if not math.isfinite(loss) or not _finite_tree(grad):
            continue
        updates, next_state = transform.update(grad, state, params)
        if not _finite_tree(updates) or not _finite_tree(next_state):
            continue
        if not math.isfinite(archive_loss):
            params, state = optax.apply_updates(params, updates), next_state
            continue
        feature_values = build_runtime_features(
            objective=objective,
            total_scored_seconds=total_scored_seconds,
            global_offset_seconds=global_offset_seconds,
            params=params,
            archive_params=archive_params,
            current_loss=loss,
            archive_loss=archive_loss,
            grad=grad,
            update=updates,
            state=state,
            best_history=best_history,
            feasible_history=feasible_history,
            prior_archive_loss=prior_archive_loss,
        )
        last = replace(
            checkpoint,
            params=jnp.asarray(params),
            optimizer_state=state,
            last_grad=jnp.asarray(grad),
            last_update=jnp.asarray(updates),
            archive_params=jnp.asarray(archive_params),
            archive_loss=archive_loss,
            eval_count=checkpoint.eval_count
            + int(objective.eval_count)
            - initial_objective_eval_count,
            features=feature_values,
            fingerprint="",
        )
        trace.append(
            {
                "started_elapsed": evaluation_started,
                "elapsed": float(objective.time_elapsed),
                "loss": loss,
                "feasible": finite_feasible,
                "best_feasible_loss": archive_loss,
            }
        )
        params, state = optax.apply_updates(params, updates), next_state
    return last, trace


def apply_action(
    checkpoint: RuntimeCheckpoint, action: str, *, rescue_params: object | None = None
) -> RuntimeCheckpoint:
    """Apply exactly one macro-action without evaluating the Objective."""
    transform = make_transform()
    if action == CONTINUE:
        return checkpoint
    if action == RESET_CURRENT:
        return replace(checkpoint, optimizer_state=transform.init(checkpoint.params), fingerprint="")
    if action == ARCHIVE_RESET:
        params = jnp.asarray(checkpoint.archive_params)
        return replace(checkpoint, params=params, optimizer_state=transform.init(params), fingerprint="")
    if action == ROLE_PRIOR_RESCUE:
        if rescue_params is None or not _finite_tree(rescue_params):
            raise ValueError("role-prior rescue parameters are unavailable")
        params = jnp.asarray(rescue_params)
        if params.shape != np.asarray(checkpoint.params).shape:
            raise ValueError("role-prior rescue parameter shape mismatch")
        return replace(checkpoint, params=params, optimizer_state=transform.init(params), fingerprint="")
    raise ValueError(f"unknown action: {action}")


def run_prefix(
    objective: object,
    params: object,
    *,
    source: str,
    topology_seed: int,
    optimizer_seed: int,
    base_hash: str,
    total_scored_seconds: float,
) -> tuple[RuntimeCheckpoint, list[dict[str, object]]]:
    """Run the causal first 20% and return its last finite replayable state."""
    transform = make_transform()
    initial = RuntimeCheckpoint(
        params=jnp.asarray(params),
        optimizer_state=transform.init(params),
        last_grad=jnp.zeros_like(params),
        last_update=jnp.zeros_like(params),
        archive_params=jnp.asarray(params),
        archive_loss=math.inf,
        eval_count=0,
        base_hash=base_hash,
        campaign_source_fingerprint=source,
        topology_seed=topology_seed,
        optimizer_seed=optimizer_seed,
        prefix_seconds=int(objective.max_time),
        features={},
    )
    checkpoint, trace = _run_until(
        objective,
        initial,
        target_seconds=float(objective.max_time),
        total_scored_seconds=total_scored_seconds,
        global_offset_seconds=0.0,
    )
    if not math.isfinite(checkpoint.archive_loss) or not checkpoint.features:
        raise RuntimeError("prefix produced no finite feasible replayable state")
    return checkpoint, trace


def run_action_window(
    objective: object,
    checkpoint: RuntimeCheckpoint,
    *,
    trajectory: Trajectory | None,
    micro_window_seconds: float,
    total_scored_seconds: float,
    global_offset_seconds: float = 0.0,
    rescue_params: object | None = None,
    model_seconds: float = 0.0,
) -> ActionWindowResult:
    """Execute a bounded trajectory or fail closed without losing the archive."""
    started = float(objective.time_elapsed)
    if model_seconds / total_scored_seconds >= 0.05:
        return ActionWindowResult(checkpoint, (), "model overhead limit", 0.0)
    if not isinstance(trajectory, Trajectory):
        return ActionWindowResult(checkpoint, (), "invalid trajectory proposal", 0.0)
    try:
        validate_trajectory(
            trajectory,
            remaining_micro_windows=8,
            rescue_available=rescue_params is not None,
        )
    except ValueError as error:
        return ActionWindowResult(checkpoint, (), str(error), 0.0)
    current = checkpoint
    trace: list[dict[str, object]] = []
    decisions: list[dict[str, object]] = []
    futile = 0
    elapsed_micro_windows = 0
    for token in trajectory.tokens:
        before = current.archive_loss
        try:
            current = apply_action(current, token.action, rescue_params=rescue_params)
        except ValueError as error:
            return ActionWindowResult(current, tuple(trace), str(error), 0.0)
        elapsed_micro_windows += token.micro_windows
        target = min(
            float(objective.max_time),
            started + elapsed_micro_windows * micro_window_seconds,
        )
        current, token_trace = _run_until(
            objective,
            current,
            target_seconds=target,
            total_scored_seconds=total_scored_seconds,
            global_offset_seconds=global_offset_seconds,
        )
        trace.extend(token_trace)
        decisions.append(
            {
                "action": token.action,
                "micro_windows": token.micro_windows,
                "before_best_feasible_loss": before,
                "after_best_feasible_loss": current.archive_loss,
                "improvement": current.archive_loss - before,
                "after_features": current.features,
            }
        )
        futile = futile + 1 if current.archive_loss - before > -0.01 else 0
        if futile >= 3:
            boundary = atomic_boundary_evidence(
                trace,
                window_started_seconds=started,
                target_seconds=elapsed_micro_windows * micro_window_seconds,
            )
            return ActionWindowResult(
                current,
                tuple(trace),
                "three-strike futility",
                (float(objective.time_elapsed) - started) / total_scored_seconds,
                tuple(decisions),
                boundary,
            )
    boundary = atomic_boundary_evidence(
        trace,
        window_started_seconds=started,
        target_seconds=elapsed_micro_windows * micro_window_seconds,
    )
    return ActionWindowResult(
        current,
        tuple(trace),
        None,
        (float(objective.time_elapsed) - started) / total_scored_seconds,
        tuple(decisions),
        boundary,
    )


def run_archive_refinement(
    objective: object,
    checkpoint: RuntimeCheckpoint,
    *,
    total_scored_seconds: float | None = None,
    global_offset_seconds: float = 0.0,
) -> RuntimeCheckpoint:
    """Spend the remaining Objective budget refining from the feasible archive."""
    total = float(total_scored_seconds or objective.max_time)
    reanchored = apply_action(checkpoint, ARCHIVE_RESET)
    refined, _ = _run_until(
        objective,
        reanchored,
        target_seconds=float(objective.max_time),
        total_scored_seconds=total,
        global_offset_seconds=global_offset_seconds,
    )
    return refined
