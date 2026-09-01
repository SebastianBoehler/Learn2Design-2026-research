from __future__ import annotations

import hashlib
import numpy as np
import pytest

from lab.experiments.exp071 import execution, gate, optimizer, orchestrate, protocol, resource, runner


SOURCE = "b" * 64


class _FakeObjective:
    max_time = 100.0

    def __init__(self) -> None:
        self.eval_count = 0
        self.time_elapsed = 0.0
        self.started = False

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def set_space_mode(self, unbounded: bool) -> None:
        assert unbounded and not self.started

    def set_seed(self, seed: int) -> None:
        self.seed = seed

    def warmup_value_and_grad_aux(self) -> None:
        assert not self.started

    def start_logging(self) -> None:
        self.started = True

    def value_and_grad_aux(self, params):
        assert self.started
        self.eval_count += 1
        self.time_elapsed += 11.0
        values = np.asarray(params)
        return float(np.sum(values**2)), 2.0 * values, {"is_feasible": True}


def _rows(seed: int, seconds: int, delta: float) -> list[dict]:
    control_events = [
        {
            "threshold": threshold,
            "scored_seconds": threshold * seconds + 0.1,
            "reanchored_finite_feasible": True,
        }
        for threshold in (0.2, 0.6)
    ]
    dense_events = [
        {
            "threshold": threshold,
            "scored_seconds": threshold * seconds + 0.1,
            "reanchored_finite_feasible": True,
        }
        for threshold in (0.2, 0.4, 0.6, 0.8)
    ]
    common = {
        "experiment": protocol.EXPERIMENT,
        "topology_seed": seed,
        "optimizer_seed": protocol.OPTIMIZER_SEED,
        "budget_seconds": seconds,
        "campaign_source_fingerprint": SOURCE,
        "base_hash": f"{seed:064x}",
        "fork_state_fingerprint": f"{seed + 1:064x}",
        "status": "success",
        "strict_clock_ok": True,
        "preclock_eval_count": 0,
        "retained_finite_feasible": True,
        "scored_seconds": seconds + 0.1,
    }
    return [
        common
        | {
            "arm": protocol.CONTROL,
            "best_feasible_loss": 2.0,
            "algorithm_diagnostics": {
                "reset_thresholds": [0.2, 0.6],
                "reset_events": control_events,
            },
        },
        common
        | {
            "arm": protocol.DENSE_RESET,
            "best_feasible_loss": 2.0 + delta,
            "algorithm_diagnostics": {
                "reset_thresholds": [0.2, 0.4, 0.6, 0.8],
                "reset_events": dense_events,
            },
        },
    ]


def test_protocol_freezes_long_pair_then_counterbalanced_replication() -> None:
    assert protocol.task_seconds(317) == 14_400
    assert protocol.task_seconds(318) == 3_600
    assert protocol.arm_order(317) == (protocol.CONTROL, protocol.DENSE_RESET)
    assert protocol.arm_order(318) == (protocol.DENSE_RESET, protocol.CONTROL)
    with pytest.raises(ValueError, match="outside EXP-071"):
        protocol.task_seconds(999)


def test_dense_reset_uses_one_clock_and_all_four_frozen_thresholds() -> None:
    objective = _FakeObjective()
    algorithm = optimizer.DenseArchiveReset()
    algorithm.optimize(objective, init_params=np.asarray([0.4, -0.4]), random_seed=71101)
    diagnostics = algorithm.diagnostics
    assert diagnostics["preclock_eval_count"] == 0
    assert diagnostics["reset_thresholds"] == [0.2, 0.4, 0.6, 0.8]
    assert [event["threshold"] for event in diagnostics["reset_events"]] == [0.2, 0.4, 0.6, 0.8]
    assert all(event["reanchored_finite_feasible"] for event in diagnostics["reset_events"])
    assert objective.time_elapsed >= objective.max_time


def test_reset_fails_closed_if_no_feasible_archive_exists_at_threshold() -> None:
    class InfeasibleObjective(_FakeObjective):
        def value_and_grad_aux(self, params):
            loss, grads, _ = super().value_and_grad_aux(params)
            return loss, grads, {"is_feasible": False}

    with pytest.raises(RuntimeError, match="no finite feasible archive"):
        optimizer.DenseArchiveReset().optimize(
            InfeasibleObjective(), init_params=np.asarray([0.4, -0.4]), random_seed=71101
        )


def test_long_gate_spends_replication_only_for_meaningful_dense_reset_win() -> None:
    replicate = gate.summarize(_rows(317, 14_400, -0.11), SOURCE)
    assert replicate["decision"] == "run_one_hour_replication"
    stop = gate.summarize(_rows(317, 14_400, -0.09), SOURCE)
    assert stop["decision"] == "stop_no_meaningful_long_win"


def test_final_gate_is_diagnostic_and_requires_both_directional_wins() -> None:
    passed = gate.summarize(
        _rows(317, 14_400, -0.20) + _rows(318, 3_600, -0.10), SOURCE
    )
    assert passed["decision"] == "retain_for_fresh_topology_breadth"
    rejected = gate.summarize(
        _rows(317, 14_400, -0.20) + _rows(318, 3_600, 0.01), SOURCE
    )
    assert rejected["decision"] == "reject_dense_reset"
    assert rejected["submission_promotion_authorized"] is False


def test_gate_rejects_pair_identity_or_reset_schedule_drift() -> None:
    rows = _rows(317, 14_400, -0.2)
    rows[1]["algorithm_diagnostics"]["reset_thresholds"] = [0.2, 0.6]
    with pytest.raises(ValueError, match="reset schedule"):
        gate.summarize(rows, SOURCE)


def test_gate_rejects_unexecuted_or_late_reset() -> None:
    rows = _rows(317, 14_400, -0.2)
    rows[1]["algorithm_diagnostics"]["reset_events"][-1]["scored_seconds"] += 121.0
    with pytest.raises(ValueError, match="reset event"):
        gate.summarize(rows, SOURCE)


def test_runpod_windows_cover_scored_tasks_and_preserve_balance_floor() -> None:
    assert resource.LONG_POD_WINDOW_SECONDS > 2 * (14_400 + execution.TASK_TIMEOUT_BUFFER_SECONDS)
    assert resource.REPLICATION_POD_WINDOW_SECONDS > 2 * (
        3_600 + execution.TASK_TIMEOUT_BUFFER_SECONDS
    )
    offer = {
        "gpuId": resource.GPU_ID,
        "displayName": "A100 SXM",
        "available": True,
        "secureCloud": True,
        "securePricePerHr": resource.GPU_RATE,
        "dataCenterAvailability": [{"dataCenterId": "US-MD-1", "stockStatus": "High"}],
    }
    long_gate = resource.validate_live_gate(
        {"clientBalance": 22.0, "currentSpendPerHr": 0.03}, [offer], wave="long"
    )
    assert long_gate["projected_balance"] >= resource.BALANCE_FLOOR
    with pytest.raises(RuntimeError, match="balance floor"):
        resource.validate_live_gate(
            {"clientBalance": 7.0, "currentSpendPerHr": 0.03},
            [offer],
            wave="replication",
        )


def test_runner_and_remote_probe_freeze_task_and_ignore_problem_stdout() -> None:
    runner.validate_task_identity(317, 71101, protocol.CONTROL, 14_400)
    with pytest.raises(ValueError, match="frozen task matrix"):
        runner.validate_task_identity(317, 71101, protocol.CONTROL, 3_600)
    output = 'UIFOProblem topology seed: 317\nPROBE_JSON={"backend":"gpu","preclock_eval_count":0}'
    assert execution.parse_probe_output(output)["backend"] == "gpu"
    command = execution.setup_command(SOURCE)
    assert "dfbench==0.3.3" in command and f"require_source('{SOURCE}')" in command


def test_control_identity_is_bound_to_frozen_submission_48_source() -> None:
    source = (
        orchestrate.ROOT
        / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"
    )
    assert hashlib.sha256(source.read_bytes()).hexdigest() == protocol.SUBMISSION48_SOURCE_SHA256


def test_provisioning_failure_deletes_exact_created_pod(tmp_path, monkeypatch) -> None:
    deleted = []
    monkeypatch.setattr(orchestrate, "_live_gate", lambda wave: {"wave": wave})
    monkeypatch.setattr(orchestrate, "command", lambda argv, timeout=None: '{"id":"pod123"}')
    monkeypatch.setattr(
        orchestrate,
        "_wait_exact",
        lambda pod_id, pod_name: (_ for _ in ()).throw(RuntimeError("GPU mismatch")),
    )
    monkeypatch.setattr(
        orchestrate, "_delete_exact", lambda pod_id, pod_name: deleted.append((pod_id, pod_name))
    )
    with pytest.raises(RuntimeError, match="GPU mismatch"):
        orchestrate._provision(
            tmp_path / "campaign.json",
            orchestrate.build_campaign(SOURCE) | {"status": "local_preflight_passed"},
            "long",
        )
    assert deleted == [("pod123", resource.LONG_POD_NAME)]


def test_failed_attempt_is_archived_only_after_provider_absence(tmp_path, monkeypatch) -> None:
    path = tmp_path / "campaign.json"
    prior = orchestrate.build_campaign(SOURCE) | {
        "status": "failed",
        "resource": {"pod_id": "deadpod", "pod_name": resource.LONG_POD_NAME},
    }
    orchestrate._write(path, prior)
    monkeypatch.setattr(orchestrate, "command", lambda argv: "[]")
    orchestrate._archive_failed_attempt(path)
    assert orchestrate._read(tmp_path / "attempts/deadpod/campaign.json") == prior

    monkeypatch.setattr(orchestrate, "command", lambda argv: '[{"id":"deadpod"}]')
    with pytest.raises(RuntimeError, match="still owns"):
        orchestrate._archive_failed_attempt(path)


def test_failed_pair_rows_are_archived_together_before_retry(tmp_path, monkeypatch) -> None:
    path = tmp_path / "campaign.json"
    results = tmp_path / "results"
    pair = results / "topology317/optimizer71101"
    pair.mkdir(parents=True)
    (pair / "arm-control.json").write_text('{"status":"success"}\n', encoding="utf-8")
    (pair / "arm-dense.json").write_text('{"status":"failed"}\n', encoding="utf-8")
    prior = orchestrate.build_campaign(SOURCE) | {
        "status": "failed",
        "failed_topology_seed": 317,
        "resource": {"pod_id": "deadpod", "pod_name": resource.LONG_POD_NAME},
    }
    orchestrate._write(path, prior)
    monkeypatch.setattr(orchestrate, "command", lambda argv: "[]")
    orchestrate._archive_failed_attempt(path, results_root=results)
    archived = tmp_path / "attempts/deadpod/results/topology317/optimizer71101"
    assert not (results / "topology317").exists()
    assert (archived / "arm-control.json").is_file()
    assert (archived / "arm-dense.json").is_file()
