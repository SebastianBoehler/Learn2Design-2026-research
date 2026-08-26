"""Canonical byte-identified active-trajectory model weights."""

from __future__ import annotations

from io import BytesIO
import hashlib
import json
import os
from pathlib import Path
import zipfile

import jax
import jax.numpy as jnp
import numpy as np

from .model import init_model


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _npy_bytes(value: object) -> bytes:
    stream = BytesIO()
    np.save(stream, np.asarray(value), allow_pickle=False)
    return stream.getvalue()


def _entry(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_STORED
    info.external_attr = 0o600 << 16
    return info


def save_weights(path: Path, params: object, metadata: dict[str, object]) -> str:
    """Write deterministic NPZ-compatible bytes and return their SHA-256."""
    if isinstance(metadata.get("feature_dim"), bool) or not isinstance(
        metadata.get("feature_dim"), int
    ):
        raise ValueError("metadata feature_dim must be an integer")
    leaves = jax.tree.leaves(params)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(f".{destination.name}.{os.getpid()}.tmp")
    with zipfile.ZipFile(temporary, "w") as archive:
        archive.writestr(
            _entry("metadata.json"),
            (json.dumps(metadata, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode(),
        )
        for index, leaf in enumerate(leaves):
            archive.writestr(_entry(f"leaf_{index:03d}.npy"), _npy_bytes(leaf))
    os.replace(temporary, destination)
    return _sha256(destination)


def load_weights(path: Path, expected_sha256: str) -> tuple[dict, dict[str, object]]:
    """Verify bytes before reconstructing the fixed model pytree."""
    source = Path(path)
    if _sha256(source) != expected_sha256:
        raise ValueError("weight SHA-256 mismatch")
    with zipfile.ZipFile(source) as archive:
        metadata = json.loads(archive.read("metadata.json"))
        feature_dim = metadata.get("feature_dim")
        if isinstance(feature_dim, bool) or not isinstance(feature_dim, int) or feature_dim < 1:
            raise ValueError("weight metadata feature_dim is invalid")
        template = init_model(jax.random.PRNGKey(0), feature_dim)
        template_leaves, tree = jax.tree.flatten(template)
        names = sorted(name for name in archive.namelist() if name.startswith("leaf_"))
        if len(names) != len(template_leaves):
            raise ValueError("weight leaf count mismatch")
        leaves = []
        for name, expected in zip(names, template_leaves, strict=True):
            actual = np.load(BytesIO(archive.read(name)), allow_pickle=False)
            expected_array = np.asarray(expected)
            if actual.shape != expected_array.shape or actual.dtype != expected_array.dtype:
                raise ValueError(f"weight shape or dtype mismatch: {name}")
            leaves.append(jnp.asarray(actual))
    return jax.tree.unflatten(tree, leaves), metadata
