"""Fingerprint-bound EXP-065 checkpoint and action reconstruction."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.active_trajectory.checkpoint import array_hash
from lab.active_trajectory.role_prior import apply_confident_role_prior_rescue

from .protocol import (
    ARTIFACT_SHA256,
    BUDGET_SECONDS,
    FORK_MANIFEST_SHA256,
    HISTORICAL_TAIL_SHA256,
    LEARNING_RATE,
    OPTIMIZER_SEED,
    TOPOLOGY_SEEDS,
)


ROOT = Path(__file__).resolve().parents[3]
HISTORICAL_ROOT = ROOT / "run_data/exp065_role_prior_action_labels"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_transform() -> optax.GradientTransformation:
    return optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))


def _public_contract_hash(objective: Objective) -> str:
    payload = {
        "problem_spec": objective.problem_spec,
        "optimization_pairs": objective.optimization_pairs,
        "bounds": np.asarray(objective.bounds, dtype=float).tolist(),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _objective(topology: int) -> Objective:
    objective = Objective(
        UIFOProblem(topology_seed=topology), max_time=BUDGET_SECONDS,
        save=["batched_loss", "batched_is_feasible"], verbose=0, display_mode="log",
    )
    objective.set_space_mode(True)
    objective.set_seed(OPTIMIZER_SEED)
    return objective


def _verified_arrays(directory: Path, manifest: dict) -> dict[str, jax.Array]:
    arrays: dict[str, jax.Array] = {}
    for entry in manifest["files"]:
        path = directory / entry["name"]
        if not path.is_file() or sha256_file(path) != entry["sha256"]:
            raise RuntimeError(f"historical fork file mismatch: {entry['name']}")
        value = np.load(path, allow_pickle=False)
        if list(value.shape) != entry["shape"] or str(value.dtype) != entry["dtype"]:
            raise RuntimeError(f"historical fork array contract mismatch: {entry['name']}")
        arrays[entry["name"]] = jnp.asarray(value)
    return arrays


def _optimizer_state(arrays: dict[str, jax.Array], params: jax.Array) -> object:
    template = make_transform().init(params)
    expected, tree = jax.tree.flatten(template)
    actual = [arrays[f"optimizer_state_{index:03d}.npy"] for index in range(len(expected))]
    if any(a.shape != e.shape or a.dtype != e.dtype for a, e in zip(actual, expected, strict=True)):
        raise RuntimeError("historical optimizer-state shape or dtype mismatch")
    return jax.tree.unflatten(tree, actual)


def load_historical_inputs(topology: int) -> dict:
    if topology not in TOPOLOGY_SEEDS:
        raise ValueError("topology is outside the frozen EXP-080 matrix")
    directory = HISTORICAL_ROOT / "results" / f"topology{topology}" / (
        f"optimizer{OPTIMIZER_SEED}/fork_state"
    )
    manifest_path = directory / "manifest.json"
    if sha256_file(manifest_path) != FORK_MANIFEST_SHA256[topology]:
        raise RuntimeError("historical fork manifest fingerprint mismatch")
    manifest = json.loads(manifest_path.read_text())
    arrays = _verified_arrays(directory, manifest)
    params, archive = arrays["params.npy"], arrays["archive_params.npy"]
    state = _optimizer_state(arrays, params)
    artifact_path = HISTORICAL_ROOT / "frozen_exp060_role_prior.json"
    if sha256_file(artifact_path) != ARTIFACT_SHA256:
        raise RuntimeError("role-prior artifact fingerprint mismatch")
    artifact = json.loads(artifact_path.read_text())
    objective = _objective(topology)
    if _public_contract_hash(objective) != manifest["public_contract_sha256"]:
        raise RuntimeError("historical public Objective contract drift")
    rescue, replay = apply_confident_role_prior_rescue(objective, params, artifact)
    actions = {"archive": archive, "rescue": jnp.asarray(rescue)}
    tails = {}
    names = {"archive": "archive-reset", "rescue": "role-prior-rescue"}
    for action, historical_name in names.items():
        path = directory.parent / f"tail-{historical_name}.json"
        if sha256_file(path) != HISTORICAL_TAIL_SHA256[(topology, action)]:
            raise RuntimeError("historical tail fingerprint mismatch")
        tails[action] = json.loads(path.read_text())
        if array_hash(actions[action]) != tails[action]["action_replay"]["start_params_hash"]:
            raise RuntimeError("historical action parameter replay mismatch")
    return {
        "manifest": manifest,
        "fork_state_fingerprint": manifest["state_fingerprint"],
        "optimizer_state": state,
        "optimizer_leaf_count": len(jax.tree.leaves(state)),
        "action_params": actions,
        "action_params_hashes": {key: array_hash(value) for key, value in actions.items()},
        "archive_loss": float(manifest["archive_loss"]),
        "historical_best_losses": {
            action: float(row["best_feasible_loss"]) for action, row in tails.items()
        },
        "rescue_replay": replay,
        "public_contract_sha256": manifest["public_contract_sha256"],
    }
