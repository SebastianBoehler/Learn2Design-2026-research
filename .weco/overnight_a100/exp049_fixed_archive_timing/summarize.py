"""Fail-closed five-pair EXP-049 gate."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import statistics

from dependency_loader import add_exp046_dependencies
from protocol import (
    CANDIDATE,
    CONTROL,
    OPTIMIZER_SEED,
    REQUIRED_PAIRED_MARGIN,
    REQUIRED_WINS,
    TOPOLOGY_SEEDS,
)
from runner import (
    CANONICAL_RESULTS_ROOT,
    frozen_source_fingerprint,
    output_path,
    require_canonical_results_root,
    require_expected_fingerprint,
    write_json_durable,
)
from timing_validation import validate_result

add_exp046_dependencies()

from evidence_validation import load_json_strict


def performance_conditions(deltas: list[float]) -> dict[str, bool]:
    complete = len(deltas) == len(TOPOLOGY_SEEDS) and all(
        math.isfinite(value) for value in deltas
    )
    if not complete:
        return {
            "candidate_wins_four_of_five": False,
            "paired_median_below_zero": False,
            "paired_mean_margin": False,
        }
    return {
        "candidate_wins_four_of_five": sum(value < 0 for value in deltas)
        >= REQUIRED_WINS,
        "paired_median_below_zero": statistics.median(deltas) < 0,
        "paired_mean_margin": statistics.fmean(deltas) <= REQUIRED_PAIRED_MARGIN,
    }


def _final_best_elapsed(row: dict) -> float | None:
    target = row.get("best_feasible_loss")
    if target is None:
        return None
    matches = [
        float(item["elapsed"])
        for item in row.get("diagnostic_trace", [])
        if item.get("best_feasible_loss") == target
    ]
    return matches[0] if matches else None


def evaluate_gate(control: dict[int, dict], candidate: dict[int, dict], expected: str) -> dict:
    pairs = []
    valid = True
    for seed in TOPOLOGY_SEEDS:
        left, right = control[seed], candidate[seed]
        try:
            validate_result(left, topology_seed=seed, arm=CONTROL, expected=expected)
            validate_result(right, topology_seed=seed, arm=CANDIDATE, expected=expected)
            pair_valid = left["base_hash"] == right["base_hash"]
        except (KeyError, RuntimeError, TypeError, ValueError):
            pair_valid = False
        valid = valid and pair_valid
        left_loss = float(left.get("best_feasible_loss", math.inf))
        right_loss = float(right.get("best_feasible_loss", math.inf))
        pairs.append(
            {
                "topology_seed": seed,
                "base_hash": right.get("base_hash"),
                "control_loss": left_loss,
                "candidate_loss": right_loss,
                "delta": right_loss - left_loss,
                "control_final_best_elapsed": _final_best_elapsed(left),
                "candidate_final_best_elapsed": _final_best_elapsed(right),
                "control_second_reset": left.get("reset_events", [{}, {}])[1],
                "candidate_second_reset": right.get("reset_events", [{}, {}])[1],
            }
        )
    deltas = [pair["delta"] for pair in pairs]
    conditions = {"all_rows_and_pairs_valid": valid, **performance_conditions(deltas)}
    return {
        "experiment": "EXP-049-fixed-archive-timing",
        "expected_source_fingerprint": expected,
        "pairs": pairs,
        "gate": {
            "passed": all(conditions.values()),
            "candidate_win_count": sum(value < 0 for value in deltas),
            "control_mean": statistics.fmean(pair["control_loss"] for pair in pairs),
            "candidate_mean": statistics.fmean(pair["candidate_loss"] for pair in pairs),
            "paired_median_delta": statistics.median(deltas),
            "paired_mean_delta": statistics.fmean(deltas),
            "conditions": conditions,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-root", type=Path, required=True)
    args = parser.parse_args()
    root = require_canonical_results_root(args.results_root)
    expected = require_expected_fingerprint()
    control = {
        seed: load_json_strict(output_path(root, seed, OPTIMIZER_SEED, CONTROL))
        for seed in TOPOLOGY_SEEDS
    }
    candidate = {
        seed: load_json_strict(output_path(root, seed, OPTIMIZER_SEED, CANDIDATE))
        for seed in TOPOLOGY_SEEDS
    }
    report = evaluate_gate(control, candidate, expected)
    write_json_durable(CANONICAL_RESULTS_ROOT / "gate_report.json", report)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
