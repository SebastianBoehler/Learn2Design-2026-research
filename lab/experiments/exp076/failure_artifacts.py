"""Exact local manifests for fetched nonzero worker results."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


class FailureArtifactInvalid(RuntimeError):
    """A fetched failure row cannot be proven durable and exact."""

    cleanup_permitted = False


def bind_failure_artifact(error: BaseException, local: Path, artifact_id: str, root: Path) -> None:
    expected = getattr(error, "failure_result", None)
    try:
        resolved = local.resolve(strict=True)
        relative = resolved.relative_to(root.resolve(strict=True))
        payload = resolved.read_bytes()
        row = json.loads(payload)
        if not isinstance(row, dict) or row != expected or row.get("status") != "failed":
            raise ValueError("failure row differs from the fetched worker result")
        with resolved.open("rb") as stream:
            os.fsync(stream.fileno())
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as cause:
        raise FailureArtifactInvalid(f"failure artifact is not durable and exact: {artifact_id}") from cause
    error.failure_artifact_id = artifact_id
    error.failure_artifact_entry = {
        "path": relative.as_posix(),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bytes": len(payload),
        "scientific_success_evidence": False,
    }


def merge_failure_manifest(ledger: dict, error: BaseException) -> dict:
    artifact_id = getattr(error, "failure_artifact_id", None)
    entry = getattr(error, "failure_artifact_entry", None)
    manifest = dict(ledger.get("failure_artifact_manifest", {}))
    if artifact_id is None and entry is None:
        return manifest
    if not isinstance(artifact_id, str) or not isinstance(entry, dict):
        raise FailureArtifactInvalid("failure artifact binding is incomplete")
    if artifact_id in manifest and manifest[artifact_id] != entry:
        raise FailureArtifactInvalid(f"failure artifact manifest conflict: {artifact_id}")
    manifest[artifact_id] = entry
    return manifest
