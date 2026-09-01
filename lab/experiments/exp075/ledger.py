"""Durable EXP-075 ledger and immutable result-manifest helpers."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from lab.experiments.exp072.runner import write_json_durable

from . import protocol
from .gate import _validate_row
from .identity import ROOT
from .runner import output_path


class EvidenceConflict(RuntimeError):
    """Local evidence differs from a previously durable manifest entry."""

    cleanup_permitted = False


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"JSON object required: {path}")
    return value


def write_json(path: Path, value: dict) -> None:
    write_json_durable(path, value)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entry(task: tuple[int, int, int, str]) -> dict[str, object]:
    path = output_path(*task)
    return {
        "path": str(path.relative_to(ROOT)),
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
    }


def add_manifest_entry(ledger: dict, task: tuple[int, int, int, str]) -> dict:
    task_id = protocol.task_id(*task)
    manifest = dict(ledger.get("result_manifest", {}))
    entry = manifest_entry(task)
    if task_id in manifest and manifest[task_id] != entry:
        raise EvidenceConflict(f"result differs from durable manifest: {task_id}")
    manifest[task_id] = entry
    return manifest


def local_manifested_success(
    task: tuple[int, int, int, str],
    ledger: dict,
    source: str,
    runtime: str,
    evaluator: str,
    identity: dict,
) -> bool:
    path = output_path(*task)
    task_id = protocol.task_id(*task)
    expected = ledger.get("result_manifest", {}).get(task_id)
    if expected is None:
        return False
    try:
        if not path.is_file():
            raise FileNotFoundError(path)
        row = read_json(path)
        if manifest_entry(task) != expected or row.get("status") != "success":
            raise EvidenceConflict(f"manifested result bytes or lifecycle changed: {task_id}")
        _validate_row(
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


def all_rows() -> list[dict]:
    return [read_json(output_path(*task)) for task in protocol.ordered_tasks()]
