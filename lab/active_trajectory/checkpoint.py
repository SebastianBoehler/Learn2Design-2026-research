"""Atomic replayable checkpoints for active trajectory experiments."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np


@dataclass(frozen=True)
class RuntimeCheckpoint:
    params: object
    optimizer_state: object
    last_grad: object
    last_update: object
    archive_params: object
    archive_loss: float
    eval_count: int
    base_hash: str
    campaign_source_fingerprint: str
    topology_seed: int
    optimizer_seed: int
    prefix_seconds: int
    features: dict[str, object]
    fingerprint: str = ""


def array_hash(value: object) -> str:
    array = np.ascontiguousarray(np.asarray(value))
    digest = hashlib.sha256()
    digest.update(str(array.dtype).encode())
    digest.update(str(array.shape).encode())
    digest.update(array.tobytes())
    return digest.hexdigest()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fingerprint(identity: dict[str, object]) -> str:
    encoded = json.dumps(identity, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _write_array(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp.npy")
    np.save(temporary, np.asarray(value), allow_pickle=False)
    os.replace(temporary, path)


def save_checkpoint(directory: Path, checkpoint: RuntimeCheckpoint) -> dict[str, object]:
    """Persist arrays first and atomically publish their manifest last."""
    state_leaves = jax.tree.leaves(checkpoint.optimizer_state)
    arrays = {
        "params.npy": checkpoint.params,
        "last_grad.npy": checkpoint.last_grad,
        "last_update.npy": checkpoint.last_update,
        "archive_params.npy": checkpoint.archive_params,
        **{f"optimizer_state_{index:03d}.npy": leaf for index, leaf in enumerate(state_leaves)},
    }
    files = []
    for name, value in arrays.items():
        path = Path(directory) / name
        _write_array(path, value)
        array = np.asarray(value)
        files.append(
            {
                "name": name,
                "sha256": _sha256(path),
                "shape": list(array.shape),
                "dtype": str(array.dtype),
            }
        )
    identity: dict[str, object] = {
        "schema_version": 1,
        "files": files,
        "optimizer_leaf_count": len(state_leaves),
        "archive_loss": float(checkpoint.archive_loss),
        "eval_count": int(checkpoint.eval_count),
        "base_hash": checkpoint.base_hash,
        "campaign_source_fingerprint": checkpoint.campaign_source_fingerprint,
        "topology_seed": int(checkpoint.topology_seed),
        "optimizer_seed": int(checkpoint.optimizer_seed),
        "prefix_seconds": int(checkpoint.prefix_seconds),
        "features": checkpoint.features,
    }
    manifest = identity | {"state_fingerprint": _fingerprint(identity)}
    destination = Path(directory) / "manifest.json"
    temporary = destination.with_name(f".manifest.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(manifest, allow_nan=False, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, destination)
    return manifest


def load_checkpoint(directory: Path, optimizer_template: object) -> RuntimeCheckpoint:
    """Verify all bytes, shapes, and dtypes before reconstructing state."""
    manifest = json.loads((Path(directory) / "manifest.json").read_text(encoding="utf-8"))
    identity = {key: value for key, value in manifest.items() if key != "state_fingerprint"}
    if _fingerprint(identity) != manifest.get("state_fingerprint"):
        raise ValueError("checkpoint manifest fingerprint mismatch")
    arrays: dict[str, jax.Array] = {}
    for entry in manifest["files"]:
        path = Path(directory) / entry["name"]
        if not path.is_file() or _sha256(path) != entry["sha256"]:
            raise ValueError(f"checkpoint mismatch: {entry['name']}")
        array = np.load(path, allow_pickle=False)
        if list(array.shape) != entry["shape"] or str(array.dtype) != entry["dtype"]:
            raise ValueError(f"checkpoint shape or dtype mismatch: {entry['name']}")
        arrays[entry["name"]] = jnp.asarray(array)
    template_leaves, tree = jax.tree.flatten(optimizer_template)
    if len(template_leaves) != int(manifest["optimizer_leaf_count"]):
        raise ValueError("checkpoint optimizer-state leaf count mismatch")
    state_leaves = []
    for index, expected in enumerate(template_leaves):
        actual = arrays[f"optimizer_state_{index:03d}.npy"]
        if actual.shape != expected.shape or actual.dtype != expected.dtype:
            raise ValueError("checkpoint optimizer-state shape or dtype mismatch")
        state_leaves.append(actual)
    return RuntimeCheckpoint(
        params=arrays["params.npy"],
        optimizer_state=jax.tree.unflatten(tree, state_leaves),
        last_grad=arrays["last_grad.npy"],
        last_update=arrays["last_update.npy"],
        archive_params=arrays["archive_params.npy"],
        archive_loss=float(manifest["archive_loss"]),
        eval_count=int(manifest["eval_count"]),
        base_hash=str(manifest["base_hash"]),
        campaign_source_fingerprint=str(manifest["campaign_source_fingerprint"]),
        topology_seed=int(manifest["topology_seed"]),
        optimizer_seed=int(manifest["optimizer_seed"]),
        prefix_seconds=int(manifest["prefix_seconds"]),
        features=dict(manifest["features"]),
        fingerprint=str(manifest["state_fingerprint"]),
    )

