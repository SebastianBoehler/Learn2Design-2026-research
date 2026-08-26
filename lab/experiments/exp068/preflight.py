"""Build the deterministic, zero-Objective-evaluation EXP-068 preflight."""

from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

import jax
import jax.numpy as jnp
import numpy as np

from lab.active_trajectory.checkpoint import RuntimeCheckpoint, load_checkpoint, save_checkpoint
from lab.active_trajectory.features import FEATURE_NAMES
from lab.active_trajectory.model import init_model, online_update, sample_trajectories, sequence_features
from lab.active_trajectory.protocol import ACTIONS, DURATIONS
from lab.active_trajectory.runtime import make_transform
from lab.active_trajectory.weights import load_weights, save_weights

from .protocol import (
    EXPERIMENT,
    MODEL_SEED,
    OPTIMIZER_SEED,
    PREFIX_SECONDS,
    SCHEDULE,
    TAIL_SECONDS,
    TOPOLOGY_SEEDS,
    TOTAL_SECONDS,
)


ROOT = Path(__file__).resolve().parents[3]


def _is_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(character in "0123456789abcdef" for character in value)


def _source_fingerprint() -> str:
    digest = hashlib.sha256()
    paths = sorted((ROOT / "lab/active_trajectory").glob("*.py"))
    paths += sorted((ROOT / "lab/experiments/exp068").glob("*.py"))
    for path in paths:
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def build_preregistration(source_sha256: str, weight_sha256: str) -> dict[str, object]:
    """Build the exact campaign contract without reading an Objective."""
    if not _is_sha256(source_sha256) or not _is_sha256(weight_sha256):
        raise ValueError("source and weight identities must be lowercase SHA-256")
    return {
        "schema_version": 1,
        "experiment": EXPERIMENT,
        "objective_evaluations": 0,
        "source_sha256": source_sha256,
        "weight_sha256": weight_sha256,
        "topology_seeds": list(TOPOLOGY_SEEDS),
        "optimizer_seed": OPTIMIZER_SEED,
        "model_seed": MODEL_SEED,
        "prefix_seconds": PREFIX_SECONDS,
        "tail_seconds": TAIL_SECONDS,
        "total_seconds": TOTAL_SECONDS,
        "schedule": SCHEDULE,
        "action_grammar": list(ACTIONS),
        "duration_micro_windows": list(DURATIONS),
        "feature_names": list(FEATURE_NAMES),
        "model": {"hidden_dim": 64, "outcome_heads": 5, "sample_count": 32},
        "online_update": {
            "learning_rate": 0.0001,
            "max_updates_per_trajectory": 1,
            "gradient_norm_cap": 1.0,
        },
        "acquisition_grid": {
            "uncertainty_weight": [0.0, 0.25, 0.5],
            "regression_weight": [1.0, 2.0],
            "runtime_weight": 0.1,
        },
        "promotion_authorized": False,
        "submission_change_authorized": False,
    }


def _synthetic_batch(params: object) -> tuple[dict[str, jax.Array], int]:
    features = jnp.linspace(-0.5, 0.5, len(FEATURE_NAMES), dtype=jnp.float32)
    trajectories = sample_trajectories(params, features, jax.random.PRNGKey(MODEL_SEED + 1))
    selected = trajectories[:3]
    batch = {
        "features": jnp.stack([features] * 3),
        "sequence_features": jnp.stack([sequence_features(row) for row in selected]),
        "first_action": jnp.asarray([ACTIONS.index(row.tokens[0].action) for row in selected]),
        "first_duration": jnp.asarray([DURATIONS.index(row.tokens[0].micro_windows) for row in selected]),
        "improvement": jnp.asarray([-0.2, 0.1, -0.05]),
        "feasible": jnp.asarray([1.0, 0.0, 1.0]),
        "runtime": jnp.asarray([0.25, 0.5, 1.0]),
    }
    return batch, len(trajectories)


def _checkpoint_probe(source_sha256: str) -> str:
    params = jnp.asarray([1.0, -1.0])
    state = make_transform().init(params)
    checkpoint = RuntimeCheckpoint(
        params=params,
        optimizer_state=state,
        last_grad=jnp.asarray([2.0, -2.0]),
        last_update=jnp.asarray([-0.2, 0.2]),
        archive_params=jnp.asarray([0.5, -0.5]),
        archive_loss=0.5,
        eval_count=1,
        base_hash="b" * 64,
        campaign_source_fingerprint=source_sha256,
        topology_seed=TOPOLOGY_SEEDS[0],
        optimizer_seed=OPTIMIZER_SEED,
        prefix_seconds=PREFIX_SECONDS,
        features={"clock_fraction": 0.2},
    )
    with tempfile.TemporaryDirectory() as raw_directory:
        directory = Path(raw_directory)
        manifest = save_checkpoint(directory, checkpoint)
        loaded = load_checkpoint(directory, state)
    if loaded.fingerprint != manifest["state_fingerprint"]:
        raise RuntimeError("synthetic checkpoint fingerprint changed after replay")
    return loaded.fingerprint


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(
        json.dumps(payload, allow_nan=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)


def run_preflight(output: Path) -> dict[str, object]:
    """Exercise model/update/checkpoint bytes without constructing an Objective."""
    destination = Path(output)
    source_sha256 = _source_fingerprint()
    params = init_model(jax.random.PRNGKey(MODEL_SEED), len(FEATURE_NAMES))
    weights = destination.with_name("initial_weights.npz")
    metadata = {
        "experiment": EXPERIMENT,
        "feature_dim": len(FEATURE_NAMES),
        "model_seed": MODEL_SEED,
    }
    weight_sha256 = save_weights(weights, params, metadata)
    loaded, loaded_metadata = load_weights(weights, weight_sha256)
    if loaded_metadata != metadata:
        raise RuntimeError("weight metadata changed after replay")
    batch, sample_count = _synthetic_batch(loaded)
    _, loss, grad_norm = online_update(loaded, batch)
    finite_update = math.isfinite(float(loss)) and math.isfinite(float(grad_norm))
    payload = build_preregistration(source_sha256, weight_sha256) | {
        "runtime": {
            "jax_backend": jax.default_backend(),
            "jax_version": jax.__version__,
        },
        "synthetic_probe": {
            "sample_count": sample_count,
            "online_update_finite": finite_update,
            "checkpoint_fingerprint": _checkpoint_probe(source_sha256),
        },
    }
    _write_json(destination, payload)
    return payload


def main() -> None:
    output = ROOT / "run_data/exp068_active_trajectory_preflight/preregistration.json"
    print(json.dumps(run_preflight(output), allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
