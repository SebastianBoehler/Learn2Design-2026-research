"""Durable EXP-076 ledger and immutable result-manifest helpers."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from lab.campaigns.durable_json import write_json_durable

from . import protocol
from .identity import ROOT
from .runner import output_path
from .validation import validate_row


class EvidenceConflict(RuntimeError):
    """Local bytes differ from an already durable manifest entry."""

    cleanup_permitted = False


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"JSON object required: {path}")
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entry(task: tuple[int, int, int, str, int]) -> dict[str, object]:
    path = output_path(*task)
    with path.open("rb") as stream:
        os.fsync(stream.fileno())
        payload = stream.read()
    return {
        "path": str(path.relative_to(ROOT)),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bytes": len(payload),
    }


def add_manifest_entry(ledger: dict, task: tuple[int, int, int, str, int]) -> dict:
    task_id = protocol.task_id(*task)
    manifest = dict(ledger.get("result_manifest", {}))
    entry = manifest_entry(task)
    if task_id in manifest and manifest[task_id] != entry:
        raise EvidenceConflict(f"result differs from durable manifest: {task_id}")
    manifest[task_id] = entry
    return manifest


def local_manifested_success(
    task: tuple[int, int, int, str, int],
    ledger: dict,
    source: str,
    runtime: str,
    evaluator: str,
    identity: dict,
) -> bool:
    path, task_id = output_path(*task), protocol.task_id(*task)
    expected = ledger.get("result_manifest", {}).get(task_id)
    if expected is None:
        return False
    try:
        row = read_json(path)
        if manifest_entry(task) != expected or row.get("status") != "success":
            raise EvidenceConflict(f"manifested result bytes or lifecycle changed: {task_id}")
        validate_row(
            row,
            source,
            runtime,
            evaluator,
            expected_base=identity.get("base_hash"),
            expected_fork=identity.get("fork_state_fingerprint"),
        )
    except EvidenceConflict:
        raise
    except (KeyError, OSError, TypeError, ValueError, json.JSONDecodeError) as error:
        raise EvidenceConflict(f"manifested result is unavailable or invalid: {task_id}") from error
    return True


def rows(tasks: tuple[tuple[int, int, int, str, int], ...]) -> list[dict]:
    return [read_json(output_path(*task)) for task in tasks]


def manifested_rows(
    tasks: tuple[tuple[int, int, int, str, int], ...],
    ledger: dict,
    source: str,
    runtime: str,
    evaluator: str,
    identities: dict[tuple[int, int], dict],
) -> list[dict]:
    for task in tasks:
        identity = identities[(task[0], task[1])]
        if not local_manifested_success(task, ledger, source, runtime, evaluator, identity):
            raise EvidenceConflict(f"result is not durably manifested: {protocol.task_id(*task)}")
    return rows(tasks)


def write_json(path: Path, value: dict) -> None:
    write_json_durable(path, value)
