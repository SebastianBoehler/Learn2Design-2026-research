"""Small pure-JAX trajectory generator and bootstrapped outcome ensemble."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import jax
import jax.numpy as jnp

from .protocol import ACTIONS, DURATIONS, ROLE_PRIOR_RESCUE, ActionToken, Trajectory


HIDDEN_DIM = 64
ENSEMBLE_SIZE = 5
SEQUENCE_FEATURE_DIM = len(ACTIONS) + len(DURATIONS) + 1


def _matrix(key, rows: int, columns: int) -> jax.Array:
    scale = jnp.sqrt(2.0 / max(rows, 1))
    return jax.random.normal(key, (rows, columns), dtype=jnp.float32) * scale


def init_model(key: jax.Array, feature_dim: int) -> dict:
    """Initialize the frozen model shape as a JAX pytree."""
    if isinstance(feature_dim, bool) or not isinstance(feature_dim, int) or feature_dim < 1:
        raise ValueError("feature_dim must be a positive integer")
    keys = iter(jax.random.split(key, 18))
    params = {
        "state": {
            "w1": _matrix(next(keys), feature_dim, HIDDEN_DIM),
            "b1": jnp.zeros(HIDDEN_DIM, dtype=jnp.float32),
            "w2": _matrix(next(keys), HIDDEN_DIM, HIDDEN_DIM),
            "b2": jnp.zeros(HIDDEN_DIM, dtype=jnp.float32),
        },
        "generator": {
            "action_w": _matrix(next(keys), HIDDEN_DIM, len(ACTIONS)),
            "action_b": jnp.zeros(len(ACTIONS), dtype=jnp.float32),
            "duration_w": _matrix(next(keys), HIDDEN_DIM, len(DURATIONS)),
            "duration_b": jnp.zeros(len(DURATIONS), dtype=jnp.float32),
            "stop_w": _matrix(next(keys), HIDDEN_DIM, 1).reshape(HIDDEN_DIM),
            "stop_b": jnp.asarray(0.0, dtype=jnp.float32),
            "action_embedding": _matrix(next(keys), len(ACTIONS), HIDDEN_DIM),
            "duration_embedding": _matrix(next(keys), len(DURATIONS), HIDDEN_DIM),
            "recurrent_w": _matrix(next(keys), HIDDEN_DIM, HIDDEN_DIM),
            "recurrent_b": jnp.zeros(HIDDEN_DIM, dtype=jnp.float32),
        },
        "outcome": tuple(
            {
                "w1": _matrix(next(keys), HIDDEN_DIM + SEQUENCE_FEATURE_DIM, HIDDEN_DIM),
                "b1": jnp.zeros(HIDDEN_DIM, dtype=jnp.float32),
                "w2": _matrix(next(keys), HIDDEN_DIM, 4),
                "b2": jnp.zeros(4, dtype=jnp.float32),
            }
            for _ in range(ENSEMBLE_SIZE)
        ),
    }
    return params


def _encode_state(params: Mapping[str, object], features: jax.Array) -> jax.Array:
    state = params["state"]
    assert isinstance(state, Mapping)
    hidden = jnp.tanh(features @ state["w1"] + state["b1"])
    return jnp.tanh(hidden @ state["w2"] + state["b2"])


def _masked_logits(logits: jax.Array, allowed: Sequence[bool]) -> jax.Array:
    mask = jnp.asarray(allowed, dtype=bool)
    return jnp.where(mask, logits, jnp.asarray(-jnp.inf, dtype=logits.dtype))


def _sample_one(
    params: Mapping[str, object],
    hidden: jax.Array,
    key: jax.Array,
    *,
    remaining_micro_windows: int,
    rescue_available: bool,
) -> Trajectory:
    generator = params["generator"]
    assert isinstance(generator, Mapping)
    tokens: list[ActionToken] = []
    remaining = remaining_micro_windows
    for _ in range(3):
        key, action_key, duration_key, stop_key = jax.random.split(key, 4)
        action_logits = hidden @ generator["action_w"] + generator["action_b"]
        action_allowed = [action != ROLE_PRIOR_RESCUE or rescue_available for action in ACTIONS]
        action_index = int(jax.random.categorical(action_key, _masked_logits(action_logits, action_allowed)))
        duration_logits = hidden @ generator["duration_w"] + generator["duration_b"]
        duration_allowed = [duration <= remaining for duration in DURATIONS]
        duration_index = int(
            jax.random.categorical(duration_key, _masked_logits(duration_logits, duration_allowed))
        )
        duration = DURATIONS[duration_index]
        tokens.append(ActionToken(ACTIONS[action_index], duration))
        remaining -= duration
        hidden = jnp.tanh(
            hidden @ generator["recurrent_w"]
            + generator["action_embedding"][action_index]
            + generator["duration_embedding"][duration_index]
            + generator["recurrent_b"]
        )
        stop_probability = jax.nn.sigmoid(hidden @ generator["stop_w"] + generator["stop_b"])
        if remaining == 0 or bool(jax.random.bernoulli(stop_key, stop_probability)):
            break
    return Trajectory(tuple(tokens))


def sample_trajectories(
    params: Mapping[str, object],
    features: jax.Array,
    key: jax.Array,
    *,
    count: int = 32,
    remaining_micro_windows: int = 8,
    rescue_available: bool = True,
) -> tuple[Trajectory, ...]:
    """Sample deterministic-with-key grammar-valid trajectories."""
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("count must be a positive integer")
    hidden = _encode_state(params, jnp.asarray(features, dtype=jnp.float32))
    return tuple(
        _sample_one(
            params,
            hidden,
            sample_key,
            remaining_micro_windows=remaining_micro_windows,
            rescue_available=rescue_available,
        )
        for sample_key in jax.random.split(key, count)
    )


def sequence_features(trajectory: Trajectory) -> jax.Array:
    """Encode action and duration histograms plus normalized length."""
    action_counts = [sum(token.action == action for token in trajectory.tokens) / 3.0 for action in ACTIONS]
    duration_counts = [
        sum(token.micro_windows == duration for token in trajectory.tokens) / 3.0
        for duration in DURATIONS
    ]
    return jnp.asarray(action_counts + duration_counts + [len(trajectory.tokens) / 3.0], dtype=jnp.float32)


def _outcome_head(head: Mapping[str, jax.Array], inputs: jax.Array) -> jax.Array:
    hidden = jnp.tanh(inputs @ head["w1"] + head["b1"])
    return hidden @ head["w2"] + head["b2"]


def predict_outcomes(
    params: Mapping[str, object], features: jax.Array, trajectories: Sequence[Trajectory]
) -> jax.Array:
    """Return ensemble x trajectory x four raw outcome predictions."""
    if not trajectories:
        raise ValueError("at least one trajectory is required")
    hidden = _encode_state(params, jnp.asarray(features, dtype=jnp.float32))
    sequences = jnp.stack([sequence_features(row) for row in trajectories])
    inputs = jnp.concatenate([jnp.repeat(hidden[None, :], len(trajectories), axis=0), sequences], axis=1)
    return jnp.stack([_outcome_head(head, inputs) for head in params["outcome"]])


def _cross_entropy(logits: jax.Array, labels: jax.Array) -> jax.Array:
    return -jnp.mean(jax.nn.log_softmax(logits)[jnp.arange(labels.shape[0]), labels])


def training_loss(params: Mapping[str, object], batch: Mapping[str, jax.Array]) -> jax.Array:
    hidden = _encode_state(params, batch["features"])
    generator = params["generator"]
    action_loss = _cross_entropy(
        hidden @ generator["action_w"] + generator["action_b"], batch["first_action"]
    )
    duration_loss = _cross_entropy(
        hidden @ generator["duration_w"] + generator["duration_b"], batch["first_duration"]
    )
    inputs = jnp.concatenate([hidden, batch["sequence_features"]], axis=1)
    outputs = jnp.stack([_outcome_head(head, inputs) for head in params["outcome"]])
    target = batch["improvement"][None, :]
    mean = outputs[:, :, 0]
    log_variance = jnp.clip(outputs[:, :, 1], -6.0, 6.0)
    regression = jnp.mean(jnp.square(mean - target) * jnp.exp(-log_variance) + log_variance)
    feasibility = jnp.mean(
        jax.nn.softplus(outputs[:, :, 2]) - batch["feasible"][None, :] * outputs[:, :, 2]
    )
    runtime = jnp.mean(jnp.square(jax.nn.sigmoid(outputs[:, :, 3]) - batch["runtime"][None, :]))
    return action_loss + duration_loss + regression + feasibility + runtime


def online_update(
    params: Mapping[str, object], batch: Mapping[str, jax.Array]
) -> tuple[dict, jax.Array, jax.Array]:
    """Apply exactly one `1e-4` update with global gradient norm capped at one."""
    loss, gradients = jax.value_and_grad(training_loss)(params, batch)
    norm = jnp.sqrt(sum(jnp.sum(jnp.square(leaf)) for leaf in jax.tree.leaves(gradients)))
    scale = jnp.minimum(1.0, 1.0 / jnp.maximum(norm, 1e-12))
    updated = jax.tree.map(lambda parameter, gradient: parameter - 1e-4 * scale * gradient, params, gradients)
    return updated, loss, norm
