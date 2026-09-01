from __future__ import annotations

import hashlib
from datetime import UTC, datetime

import pytest

from lab.experiments.exp072 import (
    execution,
    identity,
    orchestrate,
    protocol,
    resource,
    runner,
)

SOURCE = "d" * 64


def _offer() -> dict:
    return {
        "gpuId": resource.GPU_ID,
        "displayName": resource.GPU_DISPLAY,
        "available": True,
        "secureCloud": True,
        "securePricePerHr": resource.GPU_RATE,
        "dataCenterAvailability": [{"dataCenterId": "US-MD-1", "stockStatus": "High"}],
    }


def test_runner_freezes_stage_specific_task_matrix() -> None:
    runner.validate_task_identity(140, protocol.OPTIMIZER_SEED, protocol.PARALLEL, 600)
    runner.validate_task_identity(319, protocol.OPTIMIZER_SEED, protocol.PARALLEL_RESTART, 1200)
    runner.validate_task_identity(323, protocol.OPTIMIZER_SEED, protocol.CONTROL, 3600)
    with pytest.raises(ValueError, match="frozen task matrix"):
        runner.validate_task_identity(140, protocol.OPTIMIZER_SEED, protocol.CONTROL, 1200)


def test_control_is_bound_to_frozen_submission_source() -> None:
    source = orchestrate.ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == protocol.SUBMISSION48_SOURCE_SHA256


def test_budget_contract_covers_all_scored_tasks_but_never_exceeds_twelve_dollars() -> None:
    assert resource.SCORED_SECONDS == 20_400
    assert resource.POD_WINDOW_SECONDS > resource.SCORED_SECONDS
    assert resource.maximum_campaign_cost() <= resource.MAXIMUM_COST
    report = resource.validate_live_gate({"clientBalance": 28.0, "currentSpendPerHr": 0.03}, [_offer()])
    assert report["projected_balance"] >= resource.BALANCE_FLOOR
    assert report["maximum_campaign_cost"] <= 12.0
    with pytest.raises(RuntimeError, match="balance floor"):
        resource.validate_live_gate({"clientBalance": 15.0, "currentSpendPerHr": 0.03}, [_offer()])


def test_create_contract_is_exact_secure_a100_with_provider_deadline() -> None:
    deadline = datetime(2026, 9, 1, 7, tzinfo=UTC)
    arguments = resource.create_arguments(deadline)
    assert arguments[arguments.index("--name") + 1] == resource.POD_NAME
    assert arguments[arguments.index("--gpu-id") + 1] == resource.GPU_ID
    assert arguments[arguments.index("--cloud-type") + 1] == "SECURE"
    assert arguments[arguments.index("--terminate-after") + 1] == "2026-09-01T07:00:00Z"


def test_stage_transition_is_gate_bound_and_never_implies_four_hour_authority() -> None:
    assert orchestrate.next_stage({"decision": "stop_stage_a"}) is None
    assert orchestrate.next_stage({"decision": "run_stage_b"}) == "B"
    assert orchestrate.next_stage({"decision": "run_stage_c"}) == "C"
    assert orchestrate.next_stage({"decision": "retain_for_separately_approved_four_hour_confirmation"}) is None
    with pytest.raises(ValueError, match="unknown gate decision"):
        orchestrate.next_stage({"decision": "promote_submission"})


def test_remote_probe_ignores_problem_stdout_and_setup_binds_source() -> None:
    output = 'UIFOProblem topology seed: 140\nPROBE_JSON={"backend":"gpu","preclock_eval_count":0}'
    assert execution.parse_probe_output(output)["backend"] == "gpu"
    command = execution.setup_command(SOURCE)
    assert "dfbench==0.3.3" in command and f"require_source('{SOURCE}')" in command


def test_provisioning_failure_deletes_only_exact_created_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(orchestrate, "_live_gate", lambda: {"ok": True})
    monkeypatch.setattr(orchestrate, "command", lambda argv, timeout=None: '{"id":"pod072"}')
    monkeypatch.setattr(
        orchestrate,
        "_wait_exact",
        lambda pod_id, pod_name: (_ for _ in ()).throw(RuntimeError("GPU mismatch")),
    )
    monkeypatch.setattr(orchestrate, "_delete_exact", lambda pod_id, pod_name: deleted.append((pod_id, pod_name)))
    with pytest.raises(RuntimeError, match="GPU mismatch"):
        campaign_path = tmp_path / "campaign.json"
        orchestrate._provision(
            campaign_path,
            orchestrate.build_campaign(SOURCE) | {"status": "local_preflight_passed"},
        )
    assert deleted == [("pod072", resource.POD_NAME)]
    ledger = orchestrate._read(campaign_path)
    assert ledger["status"] == "failed"
    assert ledger["resource_cleanup_confirmed"] is True


def test_failed_archive_refuses_collision_or_ledger_drift(tmp_path, monkeypatch) -> None:
    campaign_path = tmp_path / "campaign.json"
    prior = orchestrate.build_campaign(SOURCE) | {
        "status": "failed",
        "resource": {"pod_id": "dead072", "pod_name": resource.POD_NAME},
    }
    orchestrate._write(campaign_path, prior)
    results = tmp_path / "results"
    result = results / "topology140/row.json"
    result.parent.mkdir(parents=True)
    orchestrate._write(result, {"campaign_source_fingerprint": SOURCE})
    collision = tmp_path / "attempts/dead072/results"
    collision.mkdir(parents=True)
    monkeypatch.setattr(orchestrate, "command", lambda argv: "[]")
    with pytest.raises(RuntimeError, match="archive already exists"):
        orchestrate._archive_failed_attempt(campaign_path, results_root=results)

    collision.rmdir()
    ledger = tmp_path / "attempts/dead072/campaign.json"
    orchestrate._write(ledger, prior | {"error": "different"})
    with pytest.raises(RuntimeError, match="archived campaign differs"):
        orchestrate._archive_failed_attempt(campaign_path, results_root=tmp_path / "absent")


def test_frozen_source_file_matches_actual_campaign_fingerprint() -> None:
    expected = identity.EXPECTED.read_text(encoding="utf-8").strip()
    assert identity.require_source(expected) == expected
