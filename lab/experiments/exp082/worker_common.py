"""Shared durable evidence checks for EXP-082 workers."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import protocol


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_probe(path: Path, source: str) -> dict:
    row = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "experiment": protocol.EXPERIMENT,
        "status": "success",
        "objective_evaluations": 0,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
    }
    if any(row.get(key) != value for key, value in required.items()):
        raise RuntimeError("probe does not match the frozen EXP-082 protocol")
    return row


def probe_identity(probe: dict, topology: int, optimizer_seed: int) -> dict:
    matches = [
        row
        for row in probe.get("task_identities", [])
        if row.get("topology_seed") == topology and row.get("optimizer_seed") == optimizer_seed
    ]
    if len(matches) != 1:
        raise RuntimeError("probe task identity is missing or ambiguous")
    return matches[0]


def require_complete_trace(row: dict, seconds: int) -> None:
    trace = row.get("trace")
    if (
        row.get("status") != "success"
        or not isinstance(trace, list)
        or not trace
        or row.get("eval_count") != len(trace)
        or float(row.get("scored_seconds", 0.0)) < seconds
        or row.get("best_feasible_loss") is None
    ):
        raise RuntimeError("EXP-082 task violated its scored trace contract")
