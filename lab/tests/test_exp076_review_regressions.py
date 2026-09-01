from __future__ import annotations

import copy
import hashlib
from pathlib import Path

import pytest

from lab.experiments.exp076 import ledger, protocol, runner, validation
from lab.experiments.exp076.validation_evidence import validate_curve


def _diagnostic_row(arm: str, *, reset_thresholds: list[float], reset_events: list[dict]) -> dict:
    return {
        "recorded_eval_count": 100,
        "best_feasible_loss": 1.0,
        "scored_seconds": protocol.BUDGET_SECONDS,
        "algorithm_diagnostics": {
            "population_size": 1,
            "generation_count": 100,
            "evaluations_per_chain": 100,
            "reset_thresholds": reset_thresholds,
            "reset_events": reset_events,
            "noise_schedule_reset": False,
            "reset_rng_draws": 0,
        },
    }


def _reset_events() -> list[dict]:
    return [
        {
            "threshold": threshold,
            "scored_seconds": threshold * protocol.BUDGET_SECONDS,
            "eval_count_before_reset": count,
            "iteration_before_reset": count,
            "reanchored_chain_count": 1,
            "best_feasible_loss_before_reset": 1.0,
            "archive_params_sha256": "a" * 64,
            "optimizer_state_reinitialized": True,
            "noise_key_sha256_before": "b" * 64,
            "noise_key_sha256_after": "b" * 64,
        }
        for threshold, count in zip(protocol.RESET_THRESHOLDS, (20, 60), strict=True)
    ]


def test_scored_time_curve_records_missed_checkpoints_without_synthetic_values() -> None:
    event = {"elapsed_seconds": 100.0, "eval_count": 1, "best_feasible_loss": 1.0}
    curve = runner._curve([event])

    assert curve["0.10"] == {"status": "missed"}
    assert curve["0.25"] == {"status": "missed"}
    assert curve["0.50"] == event | {"status": "observed"}
    row = {
        "feasible_loss_curve": curve,
        "scored_seconds": 270.0,
        "best_feasible_loss": 1.0,
        "recorded_eval_count": 1,
    }
    validate_curve(row)

    synthesized = copy.deepcopy(row)
    synthesized["feasible_loss_curve"]["0.10"] |= {
        "best_feasible_loss": None,
        "eval_count": 0,
        "elapsed_seconds": 0.0,
    }
    with pytest.raises(ValueError, match="synthesized evidence"):
        validate_curve(synthesized)


@pytest.mark.parametrize("arm", (protocol.CONTROL, protocol.NAADAM))
def test_non_reset_arms_require_empty_reset_diagnostics(arm: str) -> None:
    row = _diagnostic_row(arm, reset_thresholds=[], reset_events=[])
    validation._validate_diagnostics(row, arm, 1)

    row["algorithm_diagnostics"]["reset_thresholds"] = list(protocol.RESET_THRESHOLDS)
    with pytest.raises(ValueError, match="reset thresholds"):
        validation._validate_diagnostics(row, arm, 1)


def test_reset_iteration_must_equal_admitted_evaluations_per_chain() -> None:
    row = _diagnostic_row(
        protocol.RESET_NAADAM,
        reset_thresholds=list(protocol.RESET_THRESHOLDS),
        reset_events=_reset_events(),
    )
    validation._validate_diagnostics(row, protocol.RESET_NAADAM, 1)

    row["algorithm_diagnostics"]["reset_events"][0]["iteration_before_reset"] = 19
    with pytest.raises(ValueError, match="global iteration"):
        validation._validate_diagnostics(row, protocol.RESET_NAADAM, 1)


def test_success_manifest_fsyncs_result_bytes_before_hashing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    result = tmp_path / "results" / "row.json"
    result.parent.mkdir()
    result.write_bytes(b'{"status":"success"}\n')
    synced = False
    real_sha256 = hashlib.sha256

    def fsync(_descriptor: int) -> None:
        nonlocal synced
        synced = True

    def sha256(payload: bytes):
        assert synced is True
        return real_sha256(payload)

    monkeypatch.setattr(ledger, "ROOT", tmp_path)
    monkeypatch.setattr(ledger, "output_path", lambda *_task: result)
    monkeypatch.setattr(ledger.os, "fsync", fsync)
    monkeypatch.setattr(ledger.hashlib, "sha256", sha256)

    entry = ledger.manifest_entry(protocol.ordered_stage_a_tasks()[0])

    assert entry["sha256"] == real_sha256(result.read_bytes()).hexdigest()
    assert entry["bytes"] == result.stat().st_size
