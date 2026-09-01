from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.resilient_remote_tasks import DurableRemoteWorkerFailed
from lab.experiments.exp076 import ledger as exp076_ledger
from lab.experiments.exp076 import lifecycle as exp076_lifecycle
from lab.experiments.exp076 import orchestrate, protocol, safety
from lab.experiments.exp076.failure_artifacts import (
    FailureArtifactInvalid,
    bind_failure_artifact,
)


def _campaign(now: datetime) -> dict:
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "local_preflight_passed",
        "campaign_source_fingerprint": "a" * 64,
        "authority_audit_sha256": "audit-hash",
        "resource": {"pod_id": None, "pod_name": None},
        "result_manifest": {},
    }


def _acquired(campaign: dict, now: datetime) -> dict:
    return campaign | {
        "status": "provisioned",
        "resource": {"pod_id": "pod-exp076", "pod_name": orchestrate.POD_NAME},
        "provider_created_at": (now - timedelta(seconds=100)).isoformat(),
        "provider_terminate_after": (now + timedelta(seconds=5_000)).isoformat(),
        "live_gate_at_launch": {"available_data_centers": ["EUR-IS-3"]},
    }


def _install_happy_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, list[str]]:
    now = datetime.now(UTC)
    campaign_path = tmp_path / "campaign.json"
    audit = tmp_path / "audit.json"
    stage_a = tmp_path / "stage_a.json"
    stage_b = tmp_path / "stage_b.json"
    write_json_durable(audit, {"status": "passed"})
    write_json_durable(campaign_path, _campaign(now))
    deleted: list[str] = []
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "AUDIT", audit)
    monkeypatch.setattr(orchestrate, "STAGE_A_GATE", stage_a)
    monkeypatch.setattr(orchestrate, "STAGE_B_GATE", stage_b)
    monkeypatch.setattr(orchestrate, "require_source", lambda source: source)
    monkeypatch.setattr(
        orchestrate,
        "sha256",
        lambda path: "audit-hash" if path == audit else f"hash-{path.name}",
    )
    acquired = _acquired(_campaign(now), now)

    def acquire(path: Path, _campaign: dict) -> tuple[dict, dict]:
        orchestrate.write_json(path, acquired)
        return {"id": "pod-exp076"}, acquired

    monkeypatch.setattr(orchestrate, "_acquire", acquire)
    monkeypatch.setattr(orchestrate, "require_operation_time", lambda *_args: None)
    monkeypatch.setattr(orchestrate, "seed_remote_control_plane", lambda *_args: None)
    monkeypatch.setattr(orchestrate, "run_setup", lambda *_args: {"status": "success"})
    probe = {
        "runtime_fingerprint": "b" * 64,
        "evaluator_fingerprint": "c" * 64,
        "runtime_host_match": {"advertised_organizer_host_fields_match": False},
    }
    monkeypatch.setattr(orchestrate, "run_probe", lambda *_args: probe)
    identities = {
        (328, 76_101): {"base_hash": "d" * 64, "fork_state_fingerprint": "e" * 64},
        (329, 76_102): {"base_hash": "f" * 64, "fork_state_fingerprint": "1" * 64},
    }
    monkeypatch.setattr(orchestrate, "probe_identities", lambda _probe: identities)
    monkeypatch.setattr(orchestrate, "manifested_rows", lambda *_args: [])
    monkeypatch.setattr(
        orchestrate,
        "summarize_stage_a",
        lambda _rows: {
            "stage_b_authorized": False,
            "selected_arm": None,
            "decision": "stop_naadam_family",
        },
    )
    monkeypatch.setattr(orchestrate.provider, "delete_exact", deleted.append)
    return campaign_path, deleted


def test_launch_returns_post_cleanup_terminal_ledger(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    campaign_path, deleted = _install_happy_path(tmp_path, monkeypatch)
    monkeypatch.setattr(orchestrate, "_run_tasks", lambda *_args: None)

    result = orchestrate.launch(campaign_path)

    assert result["status"] == "complete"
    assert result["resource_cleanup_confirmed"] is True
    assert deleted == ["pod-exp076"]


def test_invalid_remote_evidence_denies_cleanup_and_requires_recovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaign_path, deleted = _install_happy_path(tmp_path, monkeypatch)

    class InvalidEvidence(RuntimeError):
        cleanup_permitted = False

    monkeypatch.setattr(
        orchestrate,
        "_run_tasks",
        lambda *_args: (_ for _ in ()).throw(InvalidEvidence("result hash drift")),
    )

    with pytest.raises(InvalidEvidence, match="hash drift"):
        orchestrate.launch(campaign_path)

    result = orchestrate.read_json(campaign_path)
    assert result["status"] == "recovery_required"
    assert result["cleanup_permitted"] is False
    assert deleted == []


def test_unclassified_interrupt_defaults_to_recovery_without_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaign_path, deleted = _install_happy_path(tmp_path, monkeypatch)
    monkeypatch.setattr(
        orchestrate,
        "_run_tasks",
        lambda *_args: (_ for _ in ()).throw(KeyboardInterrupt()),
    )

    with pytest.raises(KeyboardInterrupt):
        orchestrate.launch(campaign_path)

    result = orchestrate.read_json(campaign_path)
    assert result["status"] == "recovery_required"
    assert result["cleanup_permitted"] is False
    assert deleted == []


def test_failure_ledger_write_error_cannot_trigger_cleanup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    campaign_path, deleted = _install_happy_path(tmp_path, monkeypatch)
    monkeypatch.setattr(
        orchestrate,
        "_run_tasks",
        lambda *_args: (_ for _ in ()).throw(RuntimeError("local controller failure")),
    )
    monkeypatch.setattr(
        exp076_lifecycle,
        "write_json",
        lambda *_args: (_ for _ in ()).throw(OSError("failure ledger write failed")),
    )

    with pytest.raises(OSError, match="failure ledger write failed"):
        orchestrate.launch(campaign_path)

    assert deleted == []


def test_fetched_worker_failure_is_manifested_before_cleanup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    campaign_path, _deleted = _install_happy_path(tmp_path, monkeypatch)
    failure = DurableRemoteWorkerFailed(
        "RuntimeError: durable failure",
        {"status": "failed", "error_type": "RuntimeError", "error": "durable failure"},
    )
    failure.failure_artifact_id = "exp076-task"
    failure.failure_artifact_entry = {
        "path": "run_data/exp076_public_naadam/results/failure.json",
        "sha256": "a" * 64,
        "bytes": 123,
        "scientific_success_evidence": False,
    }
    monkeypatch.setattr(orchestrate, "_run_tasks", lambda *_args: (_ for _ in ()).throw(failure))

    def delete_after_manifest(_pod_id: str) -> None:
        ledger = orchestrate.read_json(campaign_path)
        assert ledger["failure_artifact_manifest"]["exp076-task"] == failure.failure_artifact_entry

    monkeypatch.setattr(orchestrate.provider, "delete_exact", delete_after_manifest)

    with pytest.raises(DurableRemoteWorkerFailed, match="durable failure"):
        orchestrate.launch(campaign_path)

    result = orchestrate.read_json(campaign_path)
    assert result["status"] == "failed"
    assert result["resource_cleanup_confirmed"] is True


def test_failure_artifact_binding_requires_exact_durable_bytes(tmp_path: Path) -> None:
    row = {"status": "failed", "error_type": "RuntimeError", "error": "recorded"}
    local = tmp_path / "results" / "row.json"
    write_json_durable(local, row)
    error = DurableRemoteWorkerFailed("recorded", row)

    bind_failure_artifact(error, local, "task-id", tmp_path)

    assert error.failure_artifact_entry["path"] == "results/row.json"
    assert error.failure_artifact_entry["scientific_success_evidence"] is False

    mismatched = DurableRemoteWorkerFailed("different", row | {"error": "different"})
    with pytest.raises(FailureArtifactInvalid, match="not durable and exact") as captured:
        bind_failure_artifact(mismatched, local, "task-id", tmp_path)
    assert captured.value.cleanup_permitted is False


def test_stage_b_time_gate_requires_all_three_deadlines_and_cleanup(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(safety, "seconds_remaining", lambda _deadline: 2_099)
    with pytest.raises(TimeoutError, match="complete Stage-B reserve 2100"):
        safety.require_stage_b_time("unused")
    monkeypatch.setattr(safety, "seconds_remaining", lambda _deadline: 2_100)
    safety.require_stage_b_time("unused")


def test_acquire_durably_binds_exact_id_before_provider_readiness_returns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = datetime.now(UTC)
    campaign_path = tmp_path / "campaign.json"
    campaign = _campaign(now)
    write_json_durable(campaign_path, campaign)

    def create_exact(*, on_created):
        record = {
            "pod_id": "pod-exp076",
            "pod_name": orchestrate.POD_NAME,
            "provider_created_at": now.isoformat(),
            "provider_terminate_after": (now + timedelta(seconds=5_700)).isoformat(),
            "live_gate_at_launch": {"available_data_centers": ["EUR-IS-3"]},
        }
        on_created(record)
        bound = orchestrate.read_json(campaign_path)
        assert bound["status"] == "provisioned"
        assert bound["resource"] == {
            "pod_id": "pod-exp076",
            "pod_name": orchestrate.POD_NAME,
        }
        return {"id": "pod-exp076"}, record

    monkeypatch.setattr(orchestrate.provider, "create_exact", create_exact)

    info, updated = orchestrate._acquire(campaign_path, campaign)

    assert info["id"] == "pod-exp076"
    assert updated == orchestrate.read_json(campaign_path)


def test_cleanup_recovers_from_interrupted_cleanup_running_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaign_path = tmp_path / "campaign.json"
    write_json_durable(
        campaign_path,
        {
            "status": "cleanup_running",
            "cleanup_permitted": True,
            "terminal_status_before_cleanup": "failed",
            "resource": {"pod_id": "pod-exp076", "pod_name": orchestrate.POD_NAME},
        },
    )
    deleted: list[str] = []
    monkeypatch.setattr(orchestrate.provider, "delete_exact", deleted.append)

    result = orchestrate.cleanup(campaign_path)

    assert result["status"] == "failed"
    assert result["resource_cleanup_confirmed"] is True
    assert deleted == ["pod-exp076"]


def test_gate_rows_fail_closed_when_any_task_is_not_durably_manifested(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    task = protocol.ordered_stage_a_tasks()[0]
    monkeypatch.setattr(exp076_ledger, "local_manifested_success", lambda *_args: False)

    with pytest.raises(exp076_ledger.EvidenceConflict, match="not durably manifested"):
        exp076_ledger.manifested_rows(
            (task,),
            {"result_manifest": {}},
            "a" * 64,
            "b" * 64,
            "c" * 64,
            {(task[0], task[1]): {}},
        )
