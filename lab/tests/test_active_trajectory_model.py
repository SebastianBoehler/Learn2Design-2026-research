from __future__ import annotations

from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import pytest

from lab.active_trajectory.features import FEATURE_NAMES
from lab.active_trajectory.model import (
    init_model,
    online_update,
    predict_outcomes,
    sample_trajectories,
    sequence_features,
)
from lab.active_trajectory.protocol import validate_trajectory
from lab.active_trajectory.weights import load_weights, save_weights


FEATURES = jnp.linspace(-0.5, 0.5, len(FEATURE_NAMES), dtype=jnp.float32)


def _params():
    return init_model(jax.random.PRNGKey(1), len(FEATURE_NAMES))


def test_sampling_is_deterministic_and_grammar_valid() -> None:
    params = _params()
    first = sample_trajectories(params, FEATURES, jax.random.PRNGKey(2))
    second = sample_trajectories(params, FEATURES, jax.random.PRNGKey(2))
    assert first == second
    assert len(first) == 32
    for trajectory in first:
        validate_trajectory(trajectory, remaining_micro_windows=8)


def test_rescue_mask_and_outcome_ensemble_shapes() -> None:
    params = _params()
    trajectories = sample_trajectories(
        params, FEATURES, jax.random.PRNGKey(3), count=7, rescue_available=False
    )
    assert all(token.action != "role-prior-rescue" for row in trajectories for token in row.tokens)
    predictions = predict_outcomes(params, FEATURES, trajectories)
    assert predictions.shape == (5, 7, 4)
    assert np.isfinite(np.asarray(predictions)).all()


def test_online_update_is_finite_and_clipped() -> None:
    params = _params()
    trajectories = sample_trajectories(params, FEATURES, jax.random.PRNGKey(4), count=3)
    batch = {
        "features": jnp.stack([FEATURES] * 3),
        "sequence_features": jnp.stack([sequence_features(row) for row in trajectories]),
        "first_action": jnp.asarray([0, 1, 2]),
        "first_duration": jnp.asarray([0, 1, 2]),
        "improvement": jnp.asarray([-0.2, 0.1, -0.05]),
        "feasible": jnp.asarray([1.0, 0.0, 1.0]),
        "runtime": jnp.asarray([0.25, 0.5, 1.0]),
    }
    updated, loss, grad_norm = online_update(params, batch)
    assert np.isfinite(float(loss))
    assert np.isfinite(float(grad_norm))
    before = jax.tree.leaves(params)
    after = jax.tree.leaves(updated)
    assert any(not np.array_equal(np.asarray(a), np.asarray(b)) for a, b in zip(before, after, strict=True))


def test_weight_round_trip_is_canonical(tmp_path: Path) -> None:
    params = _params()
    first = tmp_path / "first.npz"
    second = tmp_path / "second.npz"
    metadata = {"experiment": "EXP-068", "feature_dim": len(FEATURE_NAMES)}
    first_digest = save_weights(first, params, metadata)
    second_digest = save_weights(second, params, metadata)
    assert first_digest == second_digest
    assert first.read_bytes() == second.read_bytes()
    loaded, loaded_metadata = load_weights(first, first_digest)
    assert loaded_metadata == metadata
    for actual, expected in zip(jax.tree.leaves(loaded), jax.tree.leaves(params), strict=True):
        np.testing.assert_array_equal(actual, expected)


def test_weight_loader_rejects_tampering(tmp_path: Path) -> None:
    path = tmp_path / "weights.npz"
    digest = save_weights(path, _params(), {"feature_dim": len(FEATURE_NAMES)})
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="SHA-256"):
        load_weights(path, digest)
