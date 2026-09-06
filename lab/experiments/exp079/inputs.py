"""Fingerprint-bound EXP-065/078 inputs for EXP-079."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from .protocol import EXP078_RESULT_SHA256, EXP078_SOURCE, OPTIMIZER_SEED


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_exp078(path: Path, topology_seed: int) -> dict:
    if sha256_file(path) != EXP078_RESULT_SHA256[topology_seed]:
        raise RuntimeError("EXP-078 result fingerprint mismatch")
    row = json.loads(path.read_text())
    required = {"status": "success", "topology_seed": topology_seed,
                "optimizer_seed": OPTIMIZER_SEED,
                "campaign_source_fingerprint": EXP078_SOURCE, "eval_count": 15}
    if any(row.get(key) != value for key, value in required.items()):
        raise RuntimeError("EXP-078 result identity mismatch")
    if len(row.get("observations", [])) != 15:
        raise RuntimeError("EXP-078 grid is incomplete")
    return row


def load_fork(root: Path, topology_seed: int, landscape: dict) -> tuple[dict, np.ndarray, np.ndarray]:
    directory = root / f"topology{topology_seed}" / f"optimizer{OPTIMIZER_SEED}" / "fork_state"
    manifest = json.loads((directory / "manifest.json").read_text())
    required = {"topology_seed": topology_seed, "optimizer_seed": OPTIMIZER_SEED,
                "base_hash": landscape["base_hash"],
                "state_fingerprint": landscape["fork_state_fingerprint"]}
    if any(manifest.get(key) != value for key, value in required.items()):
        raise RuntimeError("fork manifest identity mismatch")
    entries = {item["name"]: item for item in manifest["files"]}
    arrays = []
    for name in ("params.npy", "archive_params.npy", "grad.npy"):
        path = directory / name
        entry = entries[name]
        if sha256_file(path) != entry["sha256"]:
            raise RuntimeError(f"fork file fingerprint mismatch: {name}")
        value = np.load(path, allow_pickle=False)
        if list(value.shape) != entry["shape"] or str(value.dtype) != entry["dtype"]:
            raise RuntimeError(f"fork array contract mismatch: {name}")
        arrays.append(np.asarray(value, dtype=np.float64).reshape(-1))
    if len({array.shape for array in arrays}) != 1:
        raise RuntimeError("fork arrays differ in shape")
    return manifest, arrays[0], arrays[1]
