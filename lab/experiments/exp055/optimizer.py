"""Strict-clock incumbent prefix and archive-versus-continue tails."""

from __future__ import annotations

import math
import jax
import jax.numpy as jnp
import numpy as np
import optax

from .checkpoint import ForkCheckpoint, array_hash
from .protocol import ARCHIVE_RESET, CONTINUE, FIRST_ARCHIVE_ACTION_SECONDS, LEARNING_RATE


def make_transform():
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))


def _finite_feasible(loss, feasible: bool) -> bool:
    return bool(feasible) and math.isfinite(float(np.asarray(loss)))


def finite_or_none(value: float) -> float | None:
    value = float(value)
    return value if math.isfinite(value) else None


def loss_features(current_loss: float, archive_loss: float) -> dict:
    current = finite_or_none(current_loss)
    archive = finite_or_none(archive_loss)
    if archive is None:
        return {
            "archive_loss": None,
            "best_feasible_loss": None,
            "current_archive_loss_gap": None,
        }
    return {
        "archive_loss": archive,
        "best_feasible_loss": archive,
        "current_archive_loss_gap": current - archive if current is not None else None,
    }


def _block(tree) -> None:
    for leaf in jax.tree.leaves(tree):
        if hasattr(leaf, "block_until_ready"):
            leaf.block_until_ready()


def _metrics(params, archive, grad, updates) -> dict:
    grad_flat = jnp.ravel(grad)
    update_flat = jnp.ravel(updates)
    grad_norm = float(np.asarray(jnp.linalg.norm(grad_flat)))
    update_norm = float(np.asarray(jnp.linalg.norm(update_flat)))
    dot = float(np.asarray(jnp.vdot(grad_flat, update_flat)))
    displacement = np.asarray(archive) - np.asarray(params)
    denominator = float(np.linalg.norm(np.asarray(grad)) * np.linalg.norm(displacement))
    alignment = (
            -dot / (grad_norm * update_norm) if grad_norm and update_norm else None
        )
    cosine = (
            float(np.dot(np.ravel(np.asarray(grad)), np.ravel(displacement)) / denominator)
            if denominator else None
        )
    return {
        "gradient_norm": finite_or_none(grad_norm),
        "update_norm": finite_or_none(update_norm),
        "descent_alignment": finite_or_none(alignment) if alignment is not None else None,
        "current_to_archive_l2": finite_or_none(np.linalg.norm(displacement)),
        "gradient_archive_displacement_cosine": finite_or_none(cosine) if cosine is not None else None,
    }


def _evaluate(objective, params):
    before = len(objective.loss_history)
    loss, grad = objective.value_and_grad(params)
    if len(objective.loss_history) == before:
        return None
    raw_feasible = bool(np.asarray(objective.is_feasible_history[-1]).reshape(-1)[-1])
    return loss, grad, raw_feasible, float(objective.time_elapsed)


def run_prefix(objective, params, *, source: str, topology_seed: int,
               optimizer_seed: int, base_hash: str) -> tuple[ForkCheckpoint, list[dict]]:
    transform = make_transform()
    state = transform.init(params)
    archive_loss, archive_params = math.inf, params
    first_action = False
    trace: list[dict] = []
    last_snapshot = None
    while not objective.budget_exceeded:
        if not first_action and objective.time_elapsed >= FIRST_ARCHIVE_ACTION_SECONDS:
            if not math.isfinite(archive_loss):
                raise RuntimeError("20% action has no finite feasible archive")
            params = jnp.array(archive_params)
            state = transform.init(params)
            first_action = True
        evaluated = _evaluate(objective, params)
        if evaluated is None:
            break
        loss, grad, raw_feasible, elapsed = evaluated
        value = float(np.asarray(loss))
        if _finite_feasible(loss, raw_feasible) and value < archive_loss:
            archive_loss, archive_params = value, jnp.array(params)
        updates, next_state = transform.update(grad, state, params)
        features = _metrics(params, archive_params, grad, updates) | {
            "current_loss": finite_or_none(value),
            "current_feasible": _finite_feasible(loss, raw_feasible),
        } | loss_features(value, archive_loss)
        trace.append({"eval_index": int(objective.eval_count), "elapsed": elapsed} | features)
        last_snapshot = (jnp.array(params), state, jnp.array(grad), features)
        params, state = optax.apply_updates(params, updates), next_state
    if not first_action or not math.isfinite(archive_loss) or last_snapshot is None:
        raise RuntimeError("prefix did not produce the required fork state")
    params, state, grad, features = last_snapshot
    _block((params, state, grad, archive_params))
    return ForkCheckpoint(
        params=params, optimizer_state=state, grad=grad, archive_params=archive_params,
        archive_loss=archive_loss, eval_count=int(objective.eval_count),
        base_hash=base_hash,
        campaign_source_fingerprint=source, topology_seed=topology_seed,
        optimizer_seed=optimizer_seed, prefix_seconds=int(objective.max_time),
        features=features,
    ), trace


def run_tail(objective, fork: ForkCheckpoint, arm: str) -> tuple[dict, list[dict]]:
    transform = make_transform()
    if arm == CONTINUE:
        params, state = jnp.array(fork.params), fork.optimizer_state
    elif arm == ARCHIVE_RESET:
        params = jnp.array(fork.archive_params)
        state = transform.init(params)
    else:
        raise ValueError(f"unknown arm: {arm}")
    best, tail_best = float(fork.archive_loss), math.inf
    trace: list[dict] = []
    while not objective.budget_exceeded:
        evaluated = _evaluate(objective, params)
        if evaluated is None:
            break
        loss, grad, feasible, elapsed = evaluated
        value = float(np.asarray(loss))
        if _finite_feasible(loss, feasible):
            tail_best, best = min(tail_best, value), min(best, value)
        updates, state = transform.update(grad, state, params)
        trace.append({
            "eval_index": int(objective.eval_count), "elapsed": elapsed,
            "raw_loss": finite_or_none(value), "feasible": _finite_feasible(loss, feasible),
            "best_feasible_loss": best,
        })
        params = optax.apply_updates(params, updates)
    _block((params, state))
    return {
        "best_feasible_loss": best,
        "fork_best_feasible_loss": float(fork.archive_loss),
        "tail_best_feasible_loss": tail_best if math.isfinite(tail_best) else None,
        "post_fork_new_best": best < float(fork.archive_loss),
        "reanchored_archive": arm == ARCHIVE_RESET,
        "reset_optimizer": arm == ARCHIVE_RESET,
        "retained_optimizer_state": arm == CONTINUE,
        "retained_feasible_archive": True,
    }, trace
