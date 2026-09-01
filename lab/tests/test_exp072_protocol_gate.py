from __future__ import annotations

import pytest

from lab.experiments.exp072 import gate, protocol

SOURCE = "c" * 64


def _row(seed: int, arm: str, loss: float, eval_count: int) -> dict:
    seconds = protocol.task_seconds(seed)
    return {
        "experiment": protocol.EXPERIMENT,
        "stage": protocol.stage_for_seed(seed),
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
        "eval_count": eval_count,
        "scored_seconds": seconds + 0.1,
        "algorithm_diagnostics": {
            "population_size": 1 if arm == protocol.CONTROL else 8,
            "reset_thresholds": [0.2, 0.6],
            "reset_events": [
                {
                    "threshold": threshold,
                    "scored_seconds": threshold * seconds + 0.1,
                    "reanchored_chain_count": 1 if arm == protocol.CONTROL else 8,
                }
                for threshold in (0.2, 0.6)
            ],
            "restart_events": (
                []
                if arm != protocol.PARALLEL_RESTART
                else [{"scored_seconds": 0.1 * seconds, "chain_indices": [1], "kinds": ["fresh"]}]
            ),
            "finite_feasible_elite": True,
        },
    }


def _stage_a_rows(parallel_delta: float, restart_delta: float) -> list[dict]:
    rows = []
    for seed in protocol.DIAGNOSTIC_TOPOLOGY_SEEDS:
        rows.extend(
            [
                _row(seed, protocol.CONTROL, 2.0, 100),
                _row(seed, protocol.PARALLEL, 2.0 + parallel_delta, 200),
                _row(seed, protocol.PARALLEL_RESTART, 2.0 + restart_delta, 220),
            ]
        )
    return rows


def test_protocol_freezes_three_stages_and_counterbalanced_orders() -> None:
    assert protocol.DIAGNOSTIC_TOPOLOGY_SEEDS == (140, 144)
    assert protocol.FRESH_TOPOLOGY_SEEDS == (319, 320, 321, 322)
    assert protocol.REPLICATION_TOPOLOGY_SEEDS == (323,)
    assert protocol.task_seconds(140) == 600
    assert protocol.task_seconds(319) == 1200
    assert protocol.task_seconds(323) == 3600
    assert protocol.stage_a_order(140) == protocol.ARMS
    assert protocol.stage_a_order(144) == tuple(reversed(protocol.ARMS))
    assert protocol.pair_order(319, protocol.PARALLEL) == (
        protocol.CONTROL,
        protocol.PARALLEL,
    )
    assert protocol.pair_order(320, protocol.PARALLEL) == (
        protocol.PARALLEL,
        protocol.CONTROL,
    )
    with pytest.raises(ValueError, match="outside EXP-072"):
        protocol.task_seconds(999)


def test_stage_a_selects_better_eligible_parallel_family() -> None:
    report = gate.summarize_stage_a(_stage_a_rows(-0.10, -0.25), SOURCE)
    assert report["decision"] == "run_stage_b"
    assert report["selected_candidate"] == protocol.PARALLEL_RESTART
    assert report["candidate_reports"][protocol.PARALLEL_RESTART]["minimum_throughput_ratio"] >= 1.8
    assert report["submission_promotion_authorized"] is False


def test_stage_a_stops_when_throughput_or_loss_gate_fails() -> None:
    rows = _stage_a_rows(0.05, -0.25)
    for row in rows:
        if row["arm"] == protocol.PARALLEL_RESTART:
            row["eval_count"] = 170
    report = gate.summarize_stage_a(rows, SOURCE)
    assert report["decision"] == "stop_stage_a"


def test_stage_b_requires_three_wins_mean_worst_harm_and_leave_one_out() -> None:
    rows = []
    for seed, delta in zip(protocol.FRESH_TOPOLOGY_SEEDS, (-0.5, -0.4, -0.3, 0.2), strict=True):
        rows += [
            _row(seed, protocol.CONTROL, 2.0, 100),
            _row(seed, protocol.PARALLEL_RESTART, 2.0 + delta, 200),
        ]
    report = gate.summarize_stage_b(rows, SOURCE, protocol.PARALLEL_RESTART)
    assert report["decision"] == "run_stage_c"
    rows[-1]["best_feasible_loss"] = 2.8
    assert gate.summarize_stage_b(rows, SOURCE, protocol.PARALLEL_RESTART)["decision"] == "stop_stage_b"


def test_stage_c_is_diagnostic_and_never_authorizes_submission_or_four_hours() -> None:
    rows = [
        _row(323, protocol.CONTROL, 2.0, 100),
        _row(323, protocol.PARALLEL, 1.8, 190),
    ]
    report = gate.summarize_stage_c(rows, SOURCE, protocol.PARALLEL)
    assert report["decision"] == "retain_for_separately_approved_four_hour_confirmation"
    assert report["four_hour_launch_authorized"] is False
    assert report["submission_promotion_authorized"] is False


def test_gate_rejects_pair_identity_drift() -> None:
    rows = _stage_a_rows(-0.1, -0.2)
    rows[1]["fork_state_fingerprint"] = "f" * 64
    with pytest.raises(ValueError, match="initial-state"):
        gate.summarize_stage_a(rows, SOURCE)
