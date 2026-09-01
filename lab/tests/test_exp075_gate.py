from __future__ import annotations

import copy

import pytest

from lab.campaigns.runtime_provenance import canonical_fingerprint
from lab.experiments.exp075 import protocol
from lab.experiments.exp075.gate import summarize

SOURCE = "a" * 64
RUNTIME = "b" * 64
EVALUATOR = "c" * 64


def _provenance() -> dict:
    sources = {"dfbench": "d" * 64, "differometor": "e" * 64}
    packages = {"dfbench": {}, "differometor": {}}
    evaluator = canonical_fingerprint({"packages": packages, "sources": sources})
    payload = {
        "schema": "learn2design.runtime-provenance.v1",
        "packages": packages,
        "evaluator_sources": sources,
        "evaluator_fingerprint": evaluator,
    }
    value = payload | {"runtime_fingerprint": canonical_fingerprint(payload)}
    return value


PROVENANCE = _provenance()
RUNTIME = PROVENANCE["runtime_fingerprint"]
EVALUATOR = PROVENANCE["evaluator_fingerprint"]


def _row(topology: int, optimizer: int, replicate: int, arm: str, loss: float) -> dict:
    population, evals = (1, 1_200) if arm == protocol.CONTROL else (8, 2_400)
    task_id = protocol.task_id(topology, optimizer, replicate, arm)
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "task_id": task_id,
        "topology_seed": topology,
        "optimizer_seed": optimizer,
        "replicate": replicate,
        "arm": arm,
        "budget_seconds": protocol.BUDGET_SECONDS,
        "campaign_source_fingerprint": SOURCE,
        "scientific_source_fingerprint": protocol.SCIENTIFIC_SOURCE,
        "runtime_fingerprint": RUNTIME,
        "evaluator_fingerprint": EVALUATOR,
        "runtime_provenance": copy.deepcopy(PROVENANCE),
        "status": "success",
        "base_hash": f"{topology:064x}",
        "fork_state_fingerprint": f"{topology * 100_000 + optimizer:064x}",
        "preclock_eval_count": 0,
        "strict_clock_ok": True,
        "retained_finite_feasible": True,
        "best_feasible_loss": loss,
        "eval_count": evals,
        "feasible_fraction": 0.5,
        "scored_seconds": 600.0,
        "wall_seconds": 610.0,
        "wall_minus_scored_seconds": 10.0,
        "feasible_loss_curve": {
            f"{fraction:.2f}": {
                "elapsed_seconds": 600.0 * fraction,
                "eval_count": int(evals * fraction),
                "best_feasible_loss": loss,
            }
            for fraction in protocol.CHECKPOINT_FRACTIONS
        },
        "compilation_cache_policy": "fresh_task_id_directory",
        "compilation_cache_directory": f"/workspace/.jax-cache/exp075/{task_id}",
        "algorithm_diagnostics": {
            "population_size": population,
            "reset_thresholds": list(protocol.RESET_THRESHOLDS),
            "reset_events": [
                {
                    "threshold": threshold,
                    "eval_count_before_reset": int(evals * threshold),
                    "scored_seconds": protocol.BUDGET_SECONDS * threshold,
                    "reanchored_chain_count": population,
                    "best_feasible_loss_before_reset": loss + 1,
                }
                for threshold in protocol.RESET_THRESHOLDS
            ],
        },
        "equal_evaluation_trace": [
            {
                "eval_count": count,
                "elapsed_seconds": 600.0 * count / evals,
                "best_feasible_loss": loss,
                "loss_sha256": "1" * 64,
                "feasible_sha256": "2" * 64,
            }
            for count in protocol.TRACE_EVALUATIONS
            if count <= evals and count % population == 0
        ],
    }


def _passing_rows() -> list[dict]:
    rows = []
    pair_index = 0
    for topology in protocol.TOPOLOGY_SEEDS:
        for optimizer in protocol.OPTIMIZER_SEEDS:
            control_loss = 4.0
            candidate_loss = 4.1 if pair_index == 5 else 3.5
            rows.extend(
                [
                    _row(topology, optimizer, 0, protocol.CONTROL, control_loss),
                    _row(topology, optimizer, 0, protocol.PARALLEL, candidate_loss),
                ]
            )
            pair_index += 1
    rows.extend(
        [
            _row(320, 75_101, 1, protocol.CONTROL, 4.1),
            _row(320, 75_101, 1, protocol.PARALLEL, 3.6),
        ]
    )
    return rows


def _identities(rows: list[dict]) -> dict[tuple[int, int], dict]:
    return {
        (row["topology_seed"], row["optimizer_seed"]): {
            "base_hash": row["base_hash"],
            "fork_state_fingerprint": row["fork_state_fingerprint"],
        }
        for row in rows
    }


def test_gate_passes_robust_bounded_fast_repeat_consistent_matrix() -> None:
    rows = _passing_rows()
    result = summarize(rows, SOURCE, RUNTIME, EVALUATOR, _identities(rows))

    assert result["decision"] == "retain_parallel8_for_future_long_gate"
    assert result["primary_wins"] == 5
    assert all(result["gate_checks"].values())
    assert result["four_hour_launch_authorized"] is False
    assert result["submission_promotion_authorized"] is False


def test_gate_rejects_runtime_drift_before_performance_aggregation() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    rows[0]["runtime_fingerprint"] = "0" * 64

    with pytest.raises(ValueError, match="runtime fingerprint mismatch"):
        summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)


def test_gate_stops_on_contradictory_exact_repeat() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    repeated_candidate = next(row for row in rows if row["replicate"] == 1 and row["arm"] == protocol.PARALLEL)
    repeated_candidate["best_feasible_loss"] = 4.4
    for entry in repeated_candidate["feasible_loss_curve"].values():
        entry["best_feasible_loss"] = 4.4
    for entry in repeated_candidate["equal_evaluation_trace"]:
        entry["best_feasible_loss"] = 4.4

    result = summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)

    assert result["decision"] == "stop_parallel8_family"
    assert result["gate_checks"]["exact_repeat"] is False


def test_gate_rejects_missing_reset_evaluation_identity() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    del rows[0]["algorithm_diagnostics"]["reset_events"][0]["eval_count_before_reset"]

    with pytest.raises(ValueError, match="reset event lacks evaluation index"):
        summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)


def test_gate_rejects_a_row_that_differs_from_the_probe_fork() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    rows[0]["fork_state_fingerprint"] = "f" * 64

    with pytest.raises(ValueError, match="probe-bound fork hash mismatch"):
        summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)


def test_gate_allows_no_feasible_incumbent_at_an_early_reset() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    rows[0]["algorithm_diagnostics"]["reset_events"][0]["best_feasible_loss_before_reset"] = None

    result = summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)

    assert result["decision"] == "retain_parallel8_for_future_long_gate"


def test_gate_accepts_valid_negative_losses() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    rows[0]["best_feasible_loss"] = -1.0
    rows[0]["feasible_loss_curve"]["1.00"]["best_feasible_loss"] = -1.0
    for entry in rows[0]["equal_evaluation_trace"]:
        entry["best_feasible_loss"] = -1.0

    result = summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)

    assert result["decision"] == "stop_parallel8_family"


def test_gate_rejects_missing_wall_time_curve() -> None:
    rows = _passing_rows()
    identities = _identities(rows)
    del rows[0]["feasible_loss_curve"]

    with pytest.raises(ValueError, match="wall-time feasible-loss curve"):
        summarize(rows, SOURCE, RUNTIME, EVALUATOR, identities)
