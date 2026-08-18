"""Atomic, byte-verifiable EXP-055 shared-state checkpoints."""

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
class ForkCheckpoint:
    params: object
    optimizer_state: object
    grad: object
    archive_params: object
    archive_loss: float
    eval_count: int
    base_hash: str
    campaign_source_fingerprint: str
    topology_seed: int
    optimizer_seed: int
    prefix_seconds: int
    features: dict
    fingerprint: str = ""


def array_hash(value) -> str:
    array = np.ascontiguousarray(np.asarray(value))
    digest = hashlib.sha256()
    digest.update(str(array.dtype).encode())
    digest.update(str(array.shape).encode())
    digest.update(array.tobytes())
    return digest.hexdigest()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fingerprint(identity: dict) -> str:
    encoded = json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _write_array(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp.npy")
    np.save(temporary, np.asarray(value), allow_pickle=False)
    os.replace(temporary, path)


def save(directory: Path, fork: ForkCheckpoint) -> dict:
    leaves = jax.tree.leaves(fork.optimizer_state)
    arrays = {
        "params.npy": fork.params,
        "grad.npy": fork.grad,
        "archive_params.npy": fork.archive_params,
        **{f"optimizer_state_{index:03d}.npy": leaf for index, leaf in enumerate(leaves)},
    }
    files = []
    for name, value in arrays.items():
        path = directory / name
        _write_array(path, value)
        array = np.asarray(value)
        files.append(
            {"name": name, "sha256": _sha256(path), "shape": list(array.shape),
             "dtype": str(array.dtype)}
        )
    identity = {
        "schema_version": 1,
        "files": files,
        "optimizer_leaf_count": len(leaves),
        "archive_loss": float(fork.archive_loss),
        "eval_count": int(fork.eval_count),
        "base_hash": fork.base_hash,
        "campaign_source_fingerprint": fork.campaign_source_fingerprint,
        "topology_seed": int(fork.topology_seed),
        "optimizer_seed": int(fork.optimizer_seed),
        "prefix_seconds": int(fork.prefix_seconds),
        "features": fork.features,
    }
    manifest = identity | {"state_fingerprint": _fingerprint(identity)}
    temporary = directory / f".manifest.{os.getpid()}.tmp"
    temporary.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, directory / "manifest.json")
    return manifest


def load(directory: Path, optimizer_template) -> ForkCheckpoint:
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    identity = {key: value for key, value in manifest.items() if key != "state_fingerprint"}
    if _fingerprint(identity) != manifest.get("state_fingerprint"):
        raise ValueError("fork manifest fingerprint mismatch")
    arrays = {}
    for entry in manifest["files"]:
        path = directory / entry["name"]
        if not path.is_file() or _sha256(path) != entry["sha256"]:
            raise ValueError(f"fork checkpoint mismatch: {entry['name']}")
        arrays[entry["name"]] = jnp.asarray(np.load(path, allow_pickle=False))
    template_leaves, tree = jax.tree.flatten(optimizer_template)
    leaves = [arrays[f"optimizer_state_{index:03d}.npy"] for index in range(len(template_leaves))]
    if len(leaves) != int(manifest["optimizer_leaf_count"]):
        raise ValueError("optimizer-state leaf count differs")
    for actual, expected in zip(leaves, template_leaves, strict=True):
        if actual.shape != expected.shape or actual.dtype != expected.dtype:
            raise ValueError("optimizer-state leaf shape or dtype differs")
    return ForkCheckpoint(
        params=arrays["params.npy"], optimizer_state=jax.tree.unflatten(tree, leaves),
        grad=arrays["grad.npy"], archive_params=arrays["archive_params.npy"],
        archive_loss=float(manifest["archive_loss"]), eval_count=int(manifest["eval_count"]),
        base_hash=str(manifest["base_hash"]),
        campaign_source_fingerprint=str(manifest["campaign_source_fingerprint"]),
        topology_seed=int(manifest["topology_seed"]),
        optimizer_seed=int(manifest["optimizer_seed"]),
        prefix_seconds=int(manifest["prefix_seconds"]), features=dict(manifest["features"]),
        fingerprint=str(manifest["state_fingerprint"]),
    )
