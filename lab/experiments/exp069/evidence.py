"""Stage-local evidence validation for resumable EXP-069 execution."""

from __future__ import annotations

import math
from pathlib import Path

from .io import read_json
from .protocol import ARTIFACT_SHA256, DATASET_SHA256, EXPERIMENT, PREFIX_SECONDS


def load_artifact(path: Path, sha256_file) -> dict:
    if sha256_file(path) != ARTIFACT_SHA256:
        raise ValueError("role-prior artifact SHA-256 mismatch")
    artifact = read_json(path)
    if artifact.get("dataset_sha256") != DATASET_SHA256:
        raise ValueError("role-prior dataset SHA-256 mismatch")
    if artifact.get("local_gate_passed") is not True:
        raise PermissionError("role-prior artifact did not pass its local gate")
    return artifact


def require_duration(row: dict, seconds: int) -> None:
    scored = row.get("scored_seconds")
    loss = row.get("best_feasible_loss")
    if (
        isinstance(scored, bool)
        or not isinstance(scored, (int, float))
        or float(scored) < 0.98 * seconds
        or isinstance(loss, bool)
        or not isinstance(loss, (int, float))
        or not math.isfinite(float(loss))
    ):
        raise ValueError("stage row lacks a valid duration or feasible loss")


def load_prefix(path: Path, source: str, manifest: dict) -> dict:
    row = read_json(path)
    expected = {
        "experiment": EXPERIMENT,
        "stage": "prefix",
        "arm": None,
        "campaign_source_fingerprint": source,
        "artifact_sha256": ARTIFACT_SHA256,
        "dataset_sha256": DATASET_SHA256,
        "base_hash": manifest["base_hash"],
        "fork_state_fingerprint": manifest["state_fingerprint"],
        "strict_clock_ok": True,
        "preclock_eval_count": 0,
    }
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError("existing prefix differs from the frozen identity")
    require_duration(row, PREFIX_SECONDS)
    return row


def require_existing_tail(row: dict, expected: dict, seconds: int) -> None:
    required = expected | {
        "status": "success",
        "strict_clock_ok": True,
        "preclock_eval_count": 0,
    }
    if any(row.get(key) != value for key, value in required.items()):
        raise ValueError("existing tail differs from the frozen identity")
    require_duration(row, seconds)
