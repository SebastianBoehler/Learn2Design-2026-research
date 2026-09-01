from __future__ import annotations

from datetime import UTC, datetime

import numpy as np
import pytest

from lab.experiments.exp070.gate import summarize_pairs
from lab.experiments.exp070.protocol import (
    BIPOP_ADAM,
    CONTROL,
    INITIAL_TOPOLOGY_SEEDS,
    OPTIMIZER_SEED,
    arm_order,
)
from lab.experiments.exp070.resource import (
    BALANCE_FLOOR,
    GPU_ID,
    GPU_RATE,
    POD_WINDOW_SECONDS,
    create_arguments,
    validate_live_gate,
)
from lab.experiments.exp070 import runner
from lab.experiments.exp070 import orchestrate
from lab.experiments.exp070 import execution
from lab.experiments.exp070.orchestrate import (
    build_campaign,
    next_wave,
    setup_command,
    validate_launch_target,
)


SOURCE = "a" * 64


def _rows(deltas: list[float]) -> list[dict]:
    rows = []
    for seed, delta in zip(INITIAL_TOPOLOGY_SEEDS, deltas, strict=True):
        common = {
            "experiment": "EXP-070-restart-cma-basin-screen",
            "topology_seed": seed,
            "optimizer_seed": OPTIMIZER_SEED,
            "campaign_source_fingerprint": SOURCE,
            "base_hash": f"{seed:064x}",
            "fork_state_fingerprint": f"{seed + 1:064x}",
            "budget_seconds": 1200,
            "status": "success",
            "strict_clock_ok": True,
            "preclock_eval_count": 0,
            "retained_finite_feasible": True,
            "scored_seconds": 1200.1,
        }
        rows.append(
            common
            | {
                "arm": CONTROL,
                "best_feasible_loss": 2.0,
                "algorithm_diagnostics": {"finite_feasible_elite": True},
            }
        )
        rows.append(
            common
            | {
                "arm": BIPOP_ADAM,
                "best_feasible_loss": 2.0 + delta,
                "algorithm_diagnostics": {
                    "finite_feasible_elite": True,
                    "bipop_evaluations": 100,
                    "switch_scored_seconds": 300.1,
                    "scheduled_switch_seconds": 300.0,
                },
            }
        )
    return rows


def test_protocol_freezes_fresh_initial_matrix_and_counterbalances_arms() -> None:
    assert INITIAL_TOPOLOGY_SEEDS == (309, 310, 311, 312)
    assert OPTIMIZER_SEED == 70101
    assert [arm_order(seed)[0] for seed in INITIAL_TOPOLOGY_SEEDS].count(CONTROL) == 2
    assert [arm_order(seed)[0] for seed in INITIAL_TOPOLOGY_SEEDS].count(BIPOP_ADAM) == 2


def test_initial_gate_stops_only_at_zero_wins() -> None:
    stopped = summarize_pairs(_rows([0.1, 0.2, 0.3, 0.4]), SOURCE)
    assert stopped["decision"] == "stop_futility_0_of_4"
    continued = summarize_pairs(_rows([-0.1, 0.2, 0.3, 0.4]), SOURCE)
    assert continued["decision"] == "extend_to_eight"


def test_pair_gate_rejects_identity_or_lifecycle_drift() -> None:
    rows = _rows([-0.1, 0.2, 0.3, 0.4])
    rows[0]["preclock_eval_count"] = 1
    with pytest.raises(ValueError, match="preclock"):
        summarize_pairs(rows, SOURCE)


def test_pair_gate_rejects_candidate_without_feasible_cma_elite() -> None:
    rows = _rows([-0.1, 0.2, 0.3, 0.4])
    candidate = next(row for row in rows if row["arm"] == BIPOP_ADAM)
    candidate["algorithm_diagnostics"]["finite_feasible_elite"] = False
    with pytest.raises(ValueError, match="feasible BIPOP elite"):
        summarize_pairs(rows, SOURCE)


def test_runpod_gate_preserves_balance_floor_and_exact_secure_offer() -> None:
    gate = validate_live_gate(
        {"clientBalance": 30.0, "currentSpendPerHr": 0.0},
        [
            {
                "gpuId": GPU_ID,
                "displayName": "A100 SXM",
                "available": True,
                "secureCloud": True,
                "securePricePerHr": GPU_RATE,
                "dataCenterAvailability": [
                    {"dataCenterId": "EU-RO-1", "stockStatus": "High"}
                ],
            }
        ],
    )
    assert gate["projected_balance"] >= BALANCE_FLOOR
    with pytest.raises(RuntimeError, match="balance floor"):
        validate_live_gate(
            {"clientBalance": 8.0, "currentSpendPerHr": 0.0},
            [
                {
                    "gpuId": GPU_ID,
                    "displayName": "A100 SXM",
                    "available": True,
                    "secureCloud": True,
                    "securePricePerHr": GPU_RATE,
                    "dataCenterAvailability": [
                        {"dataCenterId": "EU-RO-1", "stockStatus": "High"}
                    ],
                }
            ],
        )
    deadline = datetime(2026, 9, 1, tzinfo=UTC)
    arguments = create_arguments(deadline)
    assert arguments[arguments.index("--terminate-after") + 1] == "2026-09-01T00:00:00Z"
    assert execution.TASK_TIMEOUT_SECONDS >= 1200 + 7 * 60
    assert POD_WINDOW_SECONDS > 8 * execution.TASK_TIMEOUT_SECONDS


def test_runner_summary_reduces_batched_feasibility_and_rejects_task_drift() -> None:
    loss, feasible, recorded = runner.finite_feasible_summary(
        [np.asarray([3.0, 1.0]), np.asarray([0.5, 2.0])],
        [np.asarray([True, False]), np.asarray([True, True])],
    )
    assert loss == pytest.approx(0.5)
    assert feasible == 3 and recorded == 4
    runner.validate_task_identity(309, OPTIMIZER_SEED, CONTROL, 1200)
    with pytest.raises(ValueError, match="frozen task matrix"):
        runner.validate_task_identity(999, OPTIMIZER_SEED, CONTROL, 1200)


def test_orchestrator_binds_exact_pod_and_remote_fingerprint() -> None:
    campaign = build_campaign(SOURCE, pod_id="pod123", pod_name="exact-name")
    validate_launch_target(campaign, "pod123", "exact-name")
    with pytest.raises(ValueError, match="exact approved pod"):
        validate_launch_target(campaign, "other", "exact-name")
    command = setup_command(SOURCE)
    assert "dfbench==0.3.3" in command and "cma==4.4.4" in command
    assert f"require_source('{SOURCE}')" in command


def test_orchestrator_freezes_the_conditional_extension_path() -> None:
    assert next_wave({"decision": "stop_futility_0_of_4"}) is None
    assert next_wave({"decision": "extend_to_eight"}) == (313, 314, 315, 316)


def test_provisioning_failure_deletes_the_exact_created_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(orchestrate, "_live_gate", lambda: {"balance": 30.0})
    monkeypatch.setattr(orchestrate, "command", lambda argv, timeout=None: '{"id":"pod123"}')
    monkeypatch.setattr(
        orchestrate,
        "_wait_exact",
        lambda pod_id, pod_name: (_ for _ in ()).throw(RuntimeError("GPU mismatch")),
    )
    monkeypatch.setattr(
        orchestrate, "_delete_exact", lambda pod_id, pod_name: deleted.append((pod_id, pod_name))
    )
    campaign = build_campaign(SOURCE) | {"status": "local_preflight_passed"}
    with pytest.raises(RuntimeError, match="GPU mismatch"):
        orchestrate._provision(tmp_path / "campaign.json", campaign, "exact-name")
    assert deleted == [("pod123", "exact-name")]


def test_campaign_write_failure_also_deletes_the_created_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(orchestrate, "_live_gate", lambda: {"balance": 30.0})
    monkeypatch.setattr(orchestrate, "command", lambda argv, timeout=None: '{"id":"pod123"}')
    monkeypatch.setattr(
        orchestrate, "_write", lambda path, value: (_ for _ in ()).throw(OSError("disk full"))
    )
    monkeypatch.setattr(
        orchestrate, "_delete_exact", lambda pod_id, pod_name: deleted.append((pod_id, pod_name))
    )
    with pytest.raises(OSError, match="disk full"):
        orchestrate._provision(tmp_path / "campaign.json", build_campaign(SOURCE), "exact-name")
    assert deleted == [("pod123", "exact-name")]


def test_failure_salvage_syncs_only_the_current_wave(monkeypatch) -> None:
    synced = []
    monkeypatch.setattr(execution, "sync_seed", lambda info, seed: synced.append(seed))
    execution.sync_wave({}, (313, 314, 315, 316))
    assert synced == [313, 314, 315, 316]


def test_gpu_probe_parser_ignores_public_problem_stdout() -> None:
    output = 'UIFOProblem topology seed: 309\nPROBE_JSON={"backend":"gpu","preclock_eval_count":0}'
    assert execution.parse_probe_output(output) == {
        "backend": "gpu",
        "preclock_eval_count": 0,
    }
    with pytest.raises(RuntimeError, match="0 sentinel"):
        execution.parse_probe_output("UIFOProblem topology seed: 309")


def test_failed_wave_rows_are_archived_before_refrozen_retry(tmp_path, monkeypatch) -> None:
    path = tmp_path / "campaign.json"
    results = tmp_path / "results"
    row_dir = results / "topology309/optimizer70101"
    row_dir.mkdir(parents=True)
    row = {
        "status": "success",
        "campaign_source_fingerprint": SOURCE,
    }
    orchestrate._write(row_dir / "arm-control.json", row)
    prior = build_campaign(
        SOURCE, pod_id="deadpod", pod_name=orchestrate.WAVE_A_POD_NAME
    ) | {"status": "failed"}
    orchestrate._write(path, prior)
    monkeypatch.setattr(orchestrate, "command", lambda argv: "[]")
    orchestrate._archive_failed_attempt(path, results_root=results)
    archived = tmp_path / "attempts/deadpod/results/topology309/optimizer70101/arm-control.json"
    assert not (results / "topology309").exists()
    assert orchestrate._read(archived) == row
