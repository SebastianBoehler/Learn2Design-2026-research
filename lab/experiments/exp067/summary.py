"""Independent recomputation of the frozen EXP-065 paired gate summary."""

from __future__ import annotations

import math
from typing import Any, Mapping

from .errors import EvidenceError
from .protocol import ARCHIVE_RESET, ROLE_PRIOR_RESCUE, TOPOLOGY_SEEDS


def require_summary_matches_rows(
    summary: Mapping[str, Any], rows: tuple[dict[str, object], ...]
) -> None:
    pairs = summary.get("pairs")
    if not isinstance(pairs, list):
        raise EvidenceError("summary pairs are malformed")
    by_seed: dict[int, dict[str, Any]] = {}
    for pair in pairs:
        if not isinstance(pair, dict):
            raise EvidenceError("summary pairs are malformed")
        seed = pair.get("topology_seed")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed in by_seed:
            raise EvidenceError("summary topology identities do not match the campaign")
        by_seed[seed] = pair
    if set(by_seed) != set(TOPOLOGY_SEEDS) or len(by_seed) != len(pairs):
        raise EvidenceError("summary topology identities do not match the campaign")

    deltas: list[float] = []
    for row in rows:
        pair = by_seed[row["topology_seed"]]
        delta = float(row["delta"])
        expected_numbers = {
            "archive_reset_loss": row["archive_best_feasible_loss"],
            "role_prior_rescue_loss": row["rescue_best_feasible_loss"],
            "delta": row["delta"],
            "prefix_loss_floor": row["prefix_best_feasible_loss"],
        }
        if (
            any(
                not _exact_number(pair.get(field), float(value))
                for field, value in expected_numbers.items()
            )
            or pair.get("winning_action") != row["development_label"]
        ):
            raise EvidenceError(f"summary does not match topology {row['topology_seed']} pair")
        expected_regret = {
            ARCHIVE_RESET: max(-delta, 0.0),
            ROLE_PRIOR_RESCUE: max(delta, 0.0),
        }
        action_regret = pair.get("action_regret")
        if (
            not isinstance(action_regret, Mapping)
            or set(action_regret) != set(expected_regret)
            or any(
                not _exact_number(action_regret.get(action), value)
                for action, value in expected_regret.items()
            )
        ):
            raise EvidenceError(f"summary action_regret mismatch for topology {row['topology_seed']}")
        deltas.append(delta)

    stored_deltas = summary.get("deltas_role_prior_minus_archive_reset")
    if (
        not isinstance(stored_deltas, list)
        or len(stored_deltas) != len(deltas)
        or any(not _exact_number(value, expected) for value, expected in zip(stored_deltas, deltas))
    ):
        raise EvidenceError("summary deltas do not match paired rows")
    labels = [row["development_label"] for row in rows]
    archive_wins = labels.count(ARCHIVE_RESET)
    rescue_wins = labels.count(ROLE_PRIOR_RESCUE)
    ties = labels.count("tie")
    mean_delta = sum(deltas) / len(deltas)
    median_delta = sorted(deltas)[len(deltas) // 2]
    maximum_regression = max(0.0, *deltas)
    uniform_open = rescue_wins >= 3 and mean_delta < 0.0 and maximum_regression <= 1.0
    selector_open = archive_wins >= 2 and rescue_wins >= 2
    expected_aggregates = {
        "mean_delta": mean_delta,
        "median_delta": median_delta,
        "maximum_regression": maximum_regression,
    }
    for field, expected in expected_aggregates.items():
        _require_exact_number(summary.get(field), expected, f"summary {field}")
    expected_counts = {
        "archive_reset_wins": archive_wins,
        "role_prior_wins": rescue_wins,
        "ties": ties,
        "topology_count": len(rows),
    }
    for field, expected in expected_counts.items():
        _require_exact_int(summary.get(field), expected, f"summary {field}")
    expected_flags = {
        "uniform_action_lane_open": uniform_open,
        "selector_data_lane_open": selector_open,
        "extension_authorized": uniform_open or selector_open,
    }
    for field, expected in expected_flags.items():
        if summary.get(field) is not expected:
            raise EvidenceError(f"summary {field} mismatch")


def _require_exact_number(value: object, expected: float, field: str) -> None:
    if not _exact_number(value, expected):
        raise EvidenceError(f"{field} mismatch")


def _exact_number(value: object, expected: float) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(float(value))
        and float(value) == expected
    )


def _require_exact_int(value: object, expected: int, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value != expected:
        raise EvidenceError(f"{field} mismatch")
