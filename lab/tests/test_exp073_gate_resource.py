from __future__ import annotations

from datetime import UTC, datetime

import pytest

from lab.experiments.exp073 import execution, gate, identity, orchestrate, protocol, resource, runner

SOURCE = "e" * 64


def _row(seed: int, population: int, loss: float, evaluations: int) -> dict:
    arm = protocol.arm_for_population(population)
    seconds = protocol.BUDGET_SECONDS
    return {
        "experiment": protocol.EXPERIMENT,
        "stage": "population_scaling_screen",
        "topology_seed": seed,
        "optimizer_seed": protocol.OPTIMIZER_SEED,
        "arm": arm,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": SOURCE,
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


def _rows(deltas_16=(-0.2, -0.1), deltas_32=(-0.1, 0.2)) -> list[dict]:
    rows = []
    for index, seed in enumerate(protocol.TOPOLOGY_SEEDS):
        rows.extend(
            [
                _row(seed, 8, 2.0, 1_000),
                _row(seed, 16, 2.0 + deltas_16[index], 1_800),
                _row(seed, 32, 2.0 + deltas_32[index], 2_200),
            ]
        )
    return rows


def test_gate_selects_best_eligible_larger_population_without_promoting() -> None:
    report = gate.summarize(_rows(), SOURCE)
    assert report["decision"] == "retain_parallel16_for_follow_up"
    assert report["selected_arm"] == protocol.arm_for_population(16)
    assert report["arm_reports"][protocol.arm_for_population(16)]["wins"] == 2
    assert report["fresh_topology_launch_authorized"] is False
    assert report["four_hour_launch_authorized"] is False
    assert report["submission_promotion_authorized"] is False


def test_gate_stops_if_larger_population_does_not_improve_loss_or_evaluations() -> None:
    rows = _rows(deltas_16=(0.1, 0.2), deltas_32=(0.2, 0.3))
    assert gate.summarize(rows, SOURCE)["decision"] == "stop_scaling"
    rows[1]["eval_count"] = rows[0]["eval_count"]
    report = gate.summarize(rows, SOURCE)
    assert report["decision"] == "stop_scaling"
    assert report["arm_reports"][protocol.arm_for_population(16)][
        "evaluation_count_improved_on_all_topologies"
    ] is False


def test_runner_and_order_freeze_only_six_diagnostic_tasks() -> None:
    runner.validate_task_identity(140, protocol.OPTIMIZER_SEED, protocol.ARMS[0], 600)
    assert protocol.arm_order(140) == protocol.ARMS
    assert protocol.arm_order(144) == tuple(reversed(protocol.ARMS))
    with pytest.raises(ValueError, match="frozen task matrix"):
        runner.validate_task_identity(319, protocol.OPTIMIZER_SEED, protocol.ARMS[0], 600)


def test_resource_contract_covers_resume_and_scaling_under_twelve_dollars() -> None:
    assert resource.SCORED_SECONDS == 19_200
    assert resource.POD_WINDOW_SECONDS > resource.SCORED_SECONDS
    assert resource.maximum_campaign_cost() <= resource.MAXIMUM_COST
    offer = {
        "gpuId": resource.GPU_ID,
        "displayName": resource.GPU_DISPLAY,
        "available": True,
        "secureCloud": True,
        "securePricePerHr": resource.GPU_RATE,
        "dataCenterAvailability": [{"dataCenterId": "US-MD-1", "stockStatus": "High"}],
    }
    report = resource.validate_live_gate({"clientBalance": 28.0, "currentSpendPerHr": 0.0}, [offer])
    assert report["projected_balance"] >= resource.BALANCE_FLOOR
    args = resource.create_arguments(datetime(2026, 9, 1, 8, tzinfo=UTC))
    assert args[args.index("--name") + 1] == resource.POD_NAME
    assert args[args.index("--terminate-after") + 1] == "2026-09-01T08:00:00Z"


def test_provisioning_failure_deletes_only_the_exact_created_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(orchestrate, "_live_gate", lambda: {"ok": True})
    monkeypatch.setattr(orchestrate, "command", lambda argv, timeout=None: '{"id":"pod073"}')
    monkeypatch.setattr(
        orchestrate,
        "_wait_exact",
        lambda pod_id: (_ for _ in ()).throw(RuntimeError("GPU mismatch")),
    )
    monkeypatch.setattr(orchestrate, "_delete_exact", lambda pod_id: deleted.append(pod_id))
    campaign_path = tmp_path / "campaign.json"
    with pytest.raises(RuntimeError, match="GPU mismatch"):
        orchestrate._provision(
            campaign_path,
            orchestrate.build_campaign(SOURCE) | {"status": "local_preflight_passed"},
        )
    assert deleted == ["pod073"]
    assert orchestrate._read(campaign_path)["resource_cleanup_confirmed"] is True


def test_post_creation_ledger_write_failure_still_deletes_exact_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(orchestrate, "_live_gate", lambda: {"ok": True})
    monkeypatch.setattr(orchestrate, "command", lambda argv, timeout=None: '{"id":"pod073"}')
    monkeypatch.setattr(orchestrate, "_write", lambda path, value: (_ for _ in ()).throw(OSError("disk")))
    monkeypatch.setattr(orchestrate, "_delete_exact", deleted.append)
    with pytest.raises(OSError, match="disk"):
        orchestrate._provision(
            tmp_path / "campaign.json",
            orchestrate.build_campaign(SOURCE) | {"status": "local_preflight_passed"},
        )
    assert deleted == ["pod073"]


def test_remote_preparation_seeds_accepted_exp072_rows_before_new_results(monkeypatch) -> None:
    synced = []
    monkeypatch.setattr(execution, "_rsync", lambda info, source, destination: synced.append((source, destination)))
    monkeypatch.setattr(
        execution,
        "ssh",
        lambda info, key, remote_command, timeout=None: (
            'PROBE_JSON={"backend":"gpu","preclock_eval_count":0}'
            if "PROBE_JSON" in remote_command
            else ""
        ),
    )
    execution.prepare_remote({"ssh": {"ip": "example"}}, SOURCE, "a" * 64)
    assert (
        execution.EXP072_RESULTS,
        execution.REMOTE_ROOT / execution.EXP072_RESULTS.relative_to(execution.ROOT),
    ) in synced


def test_frozen_source_file_matches_actual_campaign_fingerprint() -> None:
    expected = identity.EXPECTED.read_text(encoding="utf-8").strip()
    assert identity.require_source(expected) == expected
