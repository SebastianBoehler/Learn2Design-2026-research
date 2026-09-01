from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from lab.campaigns.remote_tasks import RemoteResultInvalid
from lab.experiments.exp075 import ledger, orchestrate, pod_contract, protocol, safety


def _pod_info(pod_id: str = "pod-1") -> dict:
    return {
        "id": pod_id,
        "name": "learn2design-exp075-replicated-parallel8-a100sxm-20260901",
        "gpuCount": 1,
        "imageName": "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04",
        "costPerHr": 1.59,
        "containerDiskInGb": 40,
        "volumeInGb": 0,
        "volumeMountPath": "/workspace",
        "runtimeStatus": "running",
        "desiredStatus": "RUNNING",
        "machine": {"gpuId": "NVIDIA A100-SXM4-80GB", "secureCloud": True},
        "ports": ["22/tcp"],
        "ssh": {"id": pod_id, "name": protocol.EXPERIMENT, "ip": "127.0.0.1", "port": 22},
    }


def test_full_operational_pod_contract_fails_closed_on_security_drift() -> None:
    info = _pod_info()
    info["ssh"]["name"] = info["name"]
    pod_contract.require_exact_running_pod(info, "pod-1")
    info["machine"]["secureCloud"] = False

    with pytest.raises(pod_contract.PodContractMismatch, match="secureCloud"):
        pod_contract.require_exact_running_pod(info, "pod-1")


def test_provider_time_reserves_worker_recovery_and_cleanup(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(safety, "seconds_remaining", lambda _deadline: 1_439.0)

    with pytest.raises(TimeoutError, match="scientific-task reserve 1440s"):
        safety.require_scientific_time("unused", 1)


def test_manifest_entry_cannot_be_rebased_after_bytes_change(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    task = protocol.ordered_tasks()[0]
    result = tmp_path / "row.json"
    result.write_text('{"status":"success"}\n', encoding="utf-8")
    monkeypatch.setattr(ledger, "ROOT", tmp_path)
    monkeypatch.setattr(ledger, "output_path", lambda *_task: result)
    first = ledger.add_manifest_entry({"result_manifest": {}}, task)
    result.write_text('{"status":"success","changed":true}\n', encoding="utf-8")

    with pytest.raises(ledger.EvidenceConflict, match="differs from durable manifest"):
        ledger.add_manifest_entry({"result_manifest": first}, task)


def test_missing_manifested_result_denies_cleanup_before_provider_time_checks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = protocol.ordered_tasks()[0]
    missing = tmp_path / "missing.json"
    monkeypatch.setattr(ledger, "output_path", lambda *_task: missing)
    manifest = {protocol.task_id(*task): {"path": "missing.json", "sha256": "a" * 64}}

    with pytest.raises(ledger.EvidenceConflict) as captured:
        ledger.local_manifested_success(
            task,
            {"result_manifest": manifest},
            "b" * 64,
            "c" * 64,
            "d" * 64,
            {"base_hash": "e" * 64, "fork_state_fingerprint": "f" * 64},
        )

    assert captured.value.cleanup_permitted is False


def _recovery_campaign(audit_path: Path, task_id: str) -> dict:
    return {
        "status": "recovery_required",
        "campaign_source_fingerprint": "a" * 64,
        "control_divergence_audit_sha256": hashlib.sha256(audit_path.read_bytes()).hexdigest(),
        "recovery_stage": "scientific_matrix_running",
        "recovery_task_id": task_id,
        "resource": {"pod_id": "pod-1", "pod_name": orchestrate.POD_NAME},
        "provider_terminate_after": "2099-01-01T00:00:00+00:00",
        "provider_created_at": "2098-12-31T20:00:00+00:00",
        "result_manifest": {},
    }


def test_recovery_keeps_cleanup_denied_before_unresolved_task(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    campaign_path, audit_path = tmp_path / "campaign.json", tmp_path / "audit.json"
    audit_path.write_text('{"launch_blocking_identity_mismatch":false}\n', encoding="utf-8")
    task_id = protocol.task_id(*protocol.ordered_tasks()[0])
    campaign = _recovery_campaign(audit_path, task_id)
    ledger.write_json(campaign_path, campaign)
    deleted: list[str] = []
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "AUDIT", audit_path)
    monkeypatch.setattr(
        orchestrate,
        "_sha256",
        lambda path: campaign["control_divergence_audit_sha256"] if path == audit_path else "f" * 64,
    )
    monkeypatch.setattr(orchestrate, "require_source", lambda _source: "a" * 64)
    monkeypatch.setattr(orchestrate, "acquire", lambda _path, row: (_pod_info(), row))
    monkeypatch.setattr(orchestrate, "require_operation_time", lambda *_args: None)
    monkeypatch.setattr(
        orchestrate,
        "seed_remote_control_plane",
        lambda *_args: (_ for _ in ()).throw(RuntimeError("seed transport failed")),
    )
    monkeypatch.setattr(orchestrate, "delete_exact", deleted.append)

    with pytest.raises(RuntimeError, match="seed transport failed"):
        orchestrate.launch(campaign_path)

    assert deleted == []
    recovered = ledger.read_json(campaign_path)
    assert recovered["status"] == "recovery_required"
    assert recovered["recovery_stage"] == "scientific_matrix_running"
    assert recovered["recovery_task_id"] == task_id


def test_crash_inflight_ledger_is_implicitly_recovered_before_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaign_path, audit_path = tmp_path / "campaign.json", tmp_path / "audit.json"
    audit_path.write_text('{"launch_blocking_identity_mismatch":false}\n', encoding="utf-8")
    task_id = protocol.task_id(*protocol.ordered_tasks()[0])
    campaign = _recovery_campaign(audit_path, task_id) | {
        "status": "scientific_matrix_running",
        "current_task_id": task_id,
        "recovery_stage": None,
        "recovery_task_id": None,
    }
    ledger.write_json(campaign_path, campaign)
    deleted: list[str] = []
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "AUDIT", audit_path)
    monkeypatch.setattr(orchestrate, "require_source", lambda _source: "a" * 64)
    monkeypatch.setattr(orchestrate, "acquire", lambda _path, row: (_pod_info(), row))
    monkeypatch.setattr(orchestrate, "require_operation_time", lambda *_args: None)
    monkeypatch.setattr(
        orchestrate,
        "seed_remote_control_plane",
        lambda *_args: (_ for _ in ()).throw(RuntimeError("observer restarted")),
    )
    monkeypatch.setattr(orchestrate, "delete_exact", deleted.append)

    with pytest.raises(RuntimeError, match="observer restarted"):
        orchestrate.launch(campaign_path)

    recovered = ledger.read_json(campaign_path)
    assert deleted == []
    assert recovered["status"] == "recovery_required"
    assert recovered["recovery_stage"] == "scientific_matrix_running"
    assert recovered["recovery_task_id"] == task_id


def test_cleanup_only_recovery_never_reenters_science(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    campaign_path = tmp_path / "campaign.json"
    ledger.write_json(
        campaign_path,
        {
            "status": "cleanup_required",
            "terminal_status_before_cleanup": "complete",
            "cleanup_permitted": True,
            "resource": {"pod_id": "pod-1", "pod_name": orchestrate.POD_NAME},
        },
    )
    deleted: list[str] = []
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "delete_exact", deleted.append)

    result = orchestrate.cleanup(campaign_path)

    assert deleted == ["pod-1"]
    assert result["status"] == "complete"
    assert result["resource_cleanup_confirmed"] is True


def test_cleanup_only_recovery_resumes_a_crash_during_cleanup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    campaign_path = tmp_path / "campaign.json"
    ledger.write_json(
        campaign_path,
        {
            "status": "cleanup_running",
            "terminal_status_before_cleanup": "failed",
            "cleanup_permitted": True,
            "resource": {"pod_id": "pod-1", "pod_name": orchestrate.POD_NAME},
        },
    )
    deleted: list[str] = []
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "delete_exact", deleted.append)

    result = orchestrate.cleanup(campaign_path)

    assert deleted == ["pod-1"]
    assert result["status"] == "failed"
    assert result["resource_cleanup_confirmed"] is True


def test_recovery_forces_remote_reconciliation_even_for_a_local_success(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    campaign_path, audit_path = tmp_path / "campaign.json", tmp_path / "audit.json"
    audit_path.write_text('{"launch_blocking_identity_mismatch":false}\n', encoding="utf-8")
    task = protocol.ordered_tasks()[0]
    campaign = _recovery_campaign(audit_path, protocol.task_id(*task))
    ledger.write_json(campaign_path, campaign)
    probe = {
        "runtime_fingerprint": "b" * 64,
        "evaluator_fingerprint": "c" * 64,
        "task_identities": [
            {
                "topology_seed": task[0],
                "optimizer_seed": task[1],
                "base_hash": "d" * 64,
                "fork_state_fingerprint": "e" * 64,
                "preclock_eval_count": 0,
            }
        ],
    }
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "AUDIT", audit_path)
    monkeypatch.setattr(
        orchestrate,
        "_sha256",
        lambda path: campaign["control_divergence_audit_sha256"] if path == audit_path else "f" * 64,
    )
    monkeypatch.setattr(orchestrate, "require_source", lambda _source: "a" * 64)
    monkeypatch.setattr(orchestrate, "acquire", lambda _path, row: (_pod_info(), row))
    monkeypatch.setattr(orchestrate, "require_operation_time", lambda *_args: None)
    monkeypatch.setattr(orchestrate, "require_scientific_time", lambda *_args: None)
    monkeypatch.setattr(orchestrate, "seed_remote_control_plane", lambda *_args: None)
    monkeypatch.setattr(orchestrate, "run_setup", lambda *_args: {"status": "success"})
    monkeypatch.setattr(orchestrate, "run_probe", lambda *_args: probe)
    monkeypatch.setattr(
        orchestrate, "probe_identities", lambda _probe: {(task[0], task[1]): probe["task_identities"][0]}
    )
    monkeypatch.setattr(protocol, "ordered_tasks", lambda: (task,))
    monkeypatch.setattr(orchestrate, "local_manifested_success", lambda *_args: True)

    def unresolved(*_args, **_kwargs) -> None:
        error = RemoteResultInvalid("reconcile")
        error.cleanup_permitted = False
        raise error

    monkeypatch.setattr(orchestrate, "run_scientific_task", unresolved)
    monkeypatch.setattr(orchestrate, "delete_exact", lambda _pod: pytest.fail("must not clean"))

    with pytest.raises(RemoteResultInvalid, match="reconcile"):
        orchestrate.launch(campaign_path)
