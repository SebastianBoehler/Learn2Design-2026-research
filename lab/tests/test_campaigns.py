from __future__ import annotations

import json
from pathlib import Path

import pytest

from lab.campaigns.cleanup import CleanupError, stop_all_exact
from lab.campaigns.events import append_event, read_events
from lab.campaigns.rows import RowExpectation, validate_row
from lab.campaigns.spec import ExperimentSpec
from lab.campaigns.telemetry import publish_queued


def _spec() -> ExperimentSpec:
    return ExperimentSpec.from_dict(
        {
            "experiment": "EXP-900-test",
            "topology_seeds": [11, 12],
            "optimizer_seed": 901,
            "arms": ["control", "candidate"],
            "prefix_seconds": 60,
            "tail_seconds": 40,
            "expected_source_fingerprint": "a" * 64,
        }
    )


def _row() -> dict:
    return {
        "experiment": "EXP-900-test",
        "stage": "tail",
        "topology_seed": 11,
        "optimizer_seed": 901,
        "arm": "candidate",
        "prefix_seconds": 60,
        "tail_seconds": 40,
        "campaign_source_fingerprint": "a" * 64,
        "base_hash": "b" * 64,
        "fork_state_fingerprint": "c" * 64,
        "status": "success",
        "best_feasible_loss": 1.25,
        "scored_seconds": 40.1,
        "strict_clock_ok": True,
    }


def test_spec_rejects_duplicate_arms_and_invalid_fingerprint() -> None:
    data = {
        "experiment": "EXP-900-test",
        "topology_seeds": [11],
        "optimizer_seed": 901,
        "arms": ["same", "same"],
        "prefix_seconds": 60,
        "tail_seconds": 40,
        "expected_source_fingerprint": "bad",
    }
    with pytest.raises(ValueError, match="arms"):
        ExperimentSpec.from_dict(data)


def test_validate_row_fails_closed_on_every_identity_and_clock_field() -> None:
    expected = RowExpectation.for_tail(
        _spec(), topology_seed=11, arm="candidate", base_hash="b" * 64,
        fork_state_fingerprint="c" * 64,
    )
    validate_row(_row(), expected)

    for field in expected.as_dict():
        invalid = _row()
        invalid[field] = "wrong"
        with pytest.raises(ValueError, match=field):
            validate_row(invalid, expected)
    with pytest.raises(ValueError, match="strict_clock_ok"):
        validate_row(_row() | {"strict_clock_ok": False}, expected)
    with pytest.raises(ValueError, match="best_feasible_loss"):
        validate_row(_row() | {"best_feasible_loss": float("inf")}, expected)
    with pytest.raises(ValueError, match="scored_seconds"):
        validate_row(_row() | {"scored_seconds": 0}, expected)
    with pytest.raises(ValueError, match="best_feasible_loss"):
        validate_row(_row() | {"best_feasible_loss": True}, expected)
    with pytest.raises(ValueError, match="scored_seconds"):
        validate_row(_row() | {"scored_seconds": True}, expected)


def test_event_log_is_append_only_and_round_trips_json(tmp_path: Path) -> None:
    path = tmp_path / "events.jsonl"
    append_event(path, {"event": "stage_started", "stage": "prefix"})
    append_event(path, {"event": "row_persisted", "sha256": "a" * 64})
    assert read_events(path) == [
        {"event": "stage_started", "stage": "prefix"},
        {"event": "row_persisted", "sha256": "a" * 64},
    ]
    assert len(path.read_text().splitlines()) == 2


def test_cleanup_attempts_every_exact_resource_before_raising() -> None:
    attempted: list[str] = []

    def stop(resource_id: str) -> None:
        attempted.append(resource_id)
        if resource_id == "pod-1":
            raise RuntimeError("provider unavailable")

    with pytest.raises(CleanupError) as error:
        stop_all_exact(("pod-1", "pod-2", "pod-3"), stop)
    assert attempted == ["pod-1", "pod-2", "pod-3"]
    assert error.value.failures == {"pod-1": "RuntimeError: provider unavailable"}


def test_telemetry_failure_does_not_mutate_or_skip_scientific_rows(tmp_path: Path) -> None:
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    payload = {"status": "success", "best_feasible_loss": 1.0}
    first.write_text(json.dumps(payload))
    second.write_text(json.dumps(payload))
    attempted: list[str] = []

    def publish(path: Path) -> str:
        attempted.append(path.name)
        if path == first:
            raise TimeoutError("offline")
        return "run-2"

    statuses = publish_queued((first, second), publish)
    assert attempted == ["first.json", "second.json"]
    assert statuses[0]["status"] == "failed"
    assert statuses[1] == {"path": str(second), "status": "published", "run_id": "run-2"}
    assert json.loads(first.read_text()) == payload
