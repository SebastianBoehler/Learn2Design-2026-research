from __future__ import annotations

from datetime import UTC, datetime

import pytest

from lab.campaigns.remote_tasks import ResourceStatus
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient
from lab.experiments.exp074 import execution, gate, identity, orchestrate, protocol, provider, resource, runner

SOURCE = "e" * 64
EXP072_SOURCE = "301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70"


def _row(
    *,
    stage: str,
    seed: int,
    optimizer_seed: int,
    arm: str,
    seconds: int,
    loss: float,
    evaluations: int,
    population: int,
) -> dict:
    return {
        "experiment": protocol.EXPERIMENT,
        "stage": stage,
        "topology_seed": seed,
        "optimizer_seed": optimizer_seed,
        "arm": arm,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": SOURCE,
        "scientific_source_fingerprint": protocol.scientific_source_for_stage(stage),
        "base_hash": f"{seed:064x}",
        "fork_state_fingerprint": f"{seed + 1:064x}",
        "status": "success",
        "strict_clock_ok": True,
        "preclock_eval_count": 0,
        "retained_finite_feasible": True,
        "best_feasible_loss": loss,
        "eval_count": evaluations,
        "algorithm_diagnostics": {
            "population_size": population,
            "reset_thresholds": list(protocol.RESET_THRESHOLDS),
            "reset_events": [
                {
                    "threshold": threshold,
                    "scored_seconds": threshold * seconds + 0.1,
                    "reanchored_chain_count": population,
                }
                for threshold in protocol.RESET_THRESHOLDS
            ],
            "restart_events": [],
            "finite_feasible_elite": True,
        },
    }


def _candidate(loss: float = 1.3, evaluations: int = 7_000) -> dict:
    return _row(
        stage=protocol.RECOVERY_STAGE,
        seed=protocol.RECOVERY_TOPOLOGY_SEED,
        optimizer_seed=protocol.RECOVERY_OPTIMIZER_SEED,
        arm=protocol.PARALLEL8,
        seconds=protocol.RECOVERY_SECONDS,
        loss=loss,
        evaluations=evaluations,
        population=8,
    )


def _control(loss: float = 1.76, evaluations: int = 3_300, inherited: bool = True) -> dict:
    row = _row(
        stage=protocol.RECOVERY_STAGE,
        seed=protocol.RECOVERY_TOPOLOGY_SEED,
        optimizer_seed=protocol.RECOVERY_OPTIMIZER_SEED,
        arm=protocol.CONTROL,
        seconds=protocol.RECOVERY_SECONDS,
        loss=loss,
        evaluations=evaluations,
        population=1,
    )
    if inherited:
        row |= {
            "experiment": "EXP-072-parallel-adam-short-horizon",
            "stage": "B",
            "campaign_source_fingerprint": EXP072_SOURCE,
        }
        row.pop("scientific_source_fingerprint")
    return row


def test_recovery_gate_passes_decisive_inherited_comparison_without_control_rerun() -> None:
    report = gate.recovery_gate(_candidate(), _control(), SOURCE, inherited_control=True)
    assert report["decision"] == "run_population_scaling"
    assert report["comparison"] == "inherited_control"
    assert report["delta"] <= protocol.DIRECT_PASS_DELTA
    assert report["throughput_ratio"] >= protocol.MIN_THROUGHPUT_RATIO
    assert report["fresh_topology_launch_authorized"] is False


def test_recovery_gate_requests_one_matched_control_only_for_ambiguous_inherited_result() -> None:
    report = gate.recovery_gate(_candidate(loss=1.7), _control(), SOURCE, inherited_control=True)
    assert report["decision"] == "run_matched_control"
    slow = gate.recovery_gate(_candidate(evaluations=5_000), _control(), SOURCE, inherited_control=True)
    assert slow["decision"] == "run_matched_control"


def test_recovery_gate_stops_on_decisive_harm_or_failed_matched_comparison() -> None:
    harmful = gate.recovery_gate(_candidate(loss=2.6), _control(), SOURCE, inherited_control=True)
    assert harmful["decision"] == "stop_recovery"
    matched = gate.recovery_gate(
        _candidate(loss=1.7),
        _control(inherited=False),
        SOURCE,
        inherited_control=False,
    )
    assert matched["decision"] == "stop_recovery"


def test_recovery_gate_requires_exact_base_and_fork_identity() -> None:
    with pytest.raises(ValueError, match="base hashes"):
        gate.recovery_gate(_candidate() | {"base_hash": "f" * 64}, _control(), SOURCE, True)
    with pytest.raises(ValueError, match="fork"):
        gate.recovery_gate(
            _candidate() | {"fork_state_fingerprint": "f" * 64},
            _control(),
            SOURCE,
            True,
        )


def test_scaling_gate_retains_only_an_eligible_larger_population() -> None:
    rows = []
    for index, seed in enumerate(protocol.SCALING_TOPOLOGY_SEEDS):
        for population, delta, evaluations in (
            (8, 0.0, 1_000),
            (16, (-0.2, -0.1)[index], 1_800),
            (32, (-0.1, 0.2)[index], 2_200),
        ):
            rows.append(
                _row(
                    stage=protocol.SCALING_STAGE,
                    seed=seed,
                    optimizer_seed=protocol.SCALING_OPTIMIZER_SEED,
                    arm=protocol.arm_for_population(population),
                    seconds=protocol.SCALING_SECONDS,
                    loss=2.0 + delta,
                    evaluations=evaluations,
                    population=population,
                )
            )
    report = gate.scaling_gate(rows, SOURCE)
    assert report["decision"] == "retain_parallel16_for_follow_up"
    assert report["fresh_topology_launch_authorized"] is False
    assert report["four_hour_launch_authorized"] is False


def test_runner_matrix_contains_only_recovery_and_diagnostic_tasks() -> None:
    runner.validate_task_identity(
        protocol.RECOVERY_TOPOLOGY_SEED,
        protocol.RECOVERY_OPTIMIZER_SEED,
        protocol.PARALLEL8,
        protocol.RECOVERY_SECONDS,
    )
    assert protocol.scaling_order(140) == protocol.SCALING_ARMS
    assert protocol.scaling_order(144) == tuple(reversed(protocol.SCALING_ARMS))
    with pytest.raises(ValueError, match="frozen task matrix"):
        runner.validate_task_identity(320, protocol.RECOVERY_OPTIMIZER_SEED, protocol.PARALLEL8, 1200)


def test_three_hour_resource_contract_is_well_below_approved_cap() -> None:
    assert resource.MAXIMUM_COST == 12.0
    assert resource.SCORED_SECONDS == 6_000
    assert resource.POD_WINDOW_SECONDS == 3 * 60 * 60
    assert resource.maximum_campaign_cost() < 5.0
    offer = {
        "gpuId": resource.GPU_ID,
        "displayName": resource.GPU_DISPLAY,
        "available": True,
        "secureCloud": True,
        "securePricePerHr": resource.GPU_RATE,
        "dataCenterAvailability": [{"dataCenterId": "US-MD-1", "stockStatus": "High"}],
    }
    report = resource.validate_live_gate({"clientBalance": 20.0, "currentSpendPerHr": 0.0}, [offer])
    assert report["projected_balance"] >= resource.BALANCE_FLOOR
    args = resource.create_arguments(datetime(2026, 9, 1, 10, tzinfo=UTC))
    assert args[args.index("--name") + 1] == resource.POD_NAME
    assert args[args.index("--terminate-after") + 1] == "2026-09-01T10:00:00Z"


def test_running_campaign_reacquires_exact_pod_without_provisioning(monkeypatch) -> None:
    observed = []
    monkeypatch.setattr(provider, "wait_exact", lambda pod_id: observed.append(pod_id) or {"id": pod_id})
    monkeypatch.setattr(
        provider,
        "provision",
        lambda path, campaign: (_ for _ in ()).throw(AssertionError("must not provision")),
    )
    campaign = orchestrate.build_campaign(SOURCE) | {
        "status": "recovery_candidate_running",
        "resource": {"pod_id": "pod074", "pod_name": resource.POD_NAME},
    }
    info, unchanged = provider.acquire(orchestrate.CAMPAIGN, campaign)
    assert info == {"id": "pod074"}
    assert unchanged is campaign
    assert observed == ["pod074"]


def test_provisioning_failure_cleans_only_the_exact_created_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(provider, "live_gate", lambda: {"ok": True})
    monkeypatch.setattr(provider, "command", lambda argv, timeout=None: '{"id":"pod074"}')
    monkeypatch.setattr(
        provider,
        "wait_exact",
        lambda pod_id: (_ for _ in ()).throw(RuntimeError("GPU mismatch")),
    )
    monkeypatch.setattr(provider, "delete_exact", deleted.append)
    path = tmp_path / "campaign.json"
    with pytest.raises(RuntimeError, match="GPU mismatch"):
        provider.provision(path, orchestrate.build_campaign(SOURCE))
    assert deleted == ["pod074"]
    assert orchestrate._read(path)["resource_cleanup_confirmed"] is True


def test_frozen_source_matches_detached_executor_and_scientific_dependencies() -> None:
    expected = identity.EXPECTED.read_text(encoding="utf-8").strip()
    assert identity.require_source(expected) == expected


def test_resource_status_and_cleanup_recognize_confirmed_exact_absence(monkeypatch) -> None:
    monkeypatch.setattr(
        execution,
        "pod_get",
        lambda pod_id: (_ for _ in ()).throw(RuntimeError("not found")),
    )
    monkeypatch.setattr(execution, "command", lambda argv: "[]")
    info = {"id": "pod074", "name": resource.POD_NAME, "ssh": {"ip": "old"}}
    assert execution._resource_status(info, resource.POD_NAME) is ResourceStatus.ABSENT

    monkeypatch.setattr(
        provider,
        "pod_get",
        lambda pod_id: (_ for _ in ()).throw(RuntimeError("not found")),
    )
    monkeypatch.setattr(provider, "command", lambda argv, timeout=None: "[]")
    provider.delete_exact("pod074")


def test_resource_recheck_refreshes_ssh_endpoint_before_reconnect(monkeypatch) -> None:
    info = {"id": "pod074", "name": resource.POD_NAME, "ssh": {"ip": "old", "port": 22}}
    monkeypatch.setattr(
        execution,
        "pod_get",
        lambda pod_id: {
            "id": pod_id,
            "name": resource.POD_NAME,
            "runtimeStatus": "running",
            "ssh": {"ip": "new", "port": 22022},
        },
    )
    assert execution._resource_status(info, resource.POD_NAME) is ResourceStatus.RUNNING
    assert info["ssh"] == {"ip": "new", "port": 22022}


def test_task_start_fails_closed_when_provider_deadline_cannot_cover_recovery_buffer() -> None:
    now = datetime(2026, 9, 1, 10, tzinfo=UTC)
    orchestrate._require_provider_time("2026-09-01T10:25:00+00:00", 600, now)
    with pytest.raises(TimeoutError, match="provider deadline"):
        orchestrate._require_provider_time("2026-09-01T10:24:59+00:00", 600, now)


def test_rsync_transport_keeps_protocol_stdin_open(tmp_path) -> None:
    client = SshRemoteTaskClient(
        info={"ssh": {"ip": "example", "port": 22}},
        key=tmp_path / "key",
        remote_python="python3",
        remote_root="/workspace/repo",
        task_root="/workspace/tasks",
        local_result=tmp_path / "row.json",
        resource_status=lambda: ResourceStatus.RUNNING,
    )
    assert " -n " not in f" {client._rsync_shell()} "
