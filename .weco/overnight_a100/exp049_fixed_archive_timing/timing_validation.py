"""Replayable mechanism validation for EXP-049 fixed timing."""

from __future__ import annotations

from dependency_loader import add_exp046_dependencies
from protocol import (
    ARMS,
    MIN_DURATION_FRACTION,
    OPTIMIZER_SEED,
    SECOND_FRACTIONS,
    SECOND_RESET_LATEST,
    SECONDS,
    TOPOLOGY_SEEDS,
)
from strict_schema import strict_success_schema

add_exp046_dependencies()

from evidence_validation import CLOCK_SEQUENCE, _archive_trace_exact
from gate_validation import (
    all_reset_posts_match_trace,
    candidate_archive_matches_pre_reset_trace,
    candidate_first_post_reverified,
    first_reset_archive_exact,
    first_reset_at_first_crossing,
    first_reset_first_post_matches_next_trace,
    full_state_reinitialized,
)


def second_timing_exact(row: dict) -> bool:
    events = row.get("reset_events")
    arm = row.get("arm")
    if not isinstance(events, list) or len(events) != 2 or arm not in ARMS:
        return False
    event = events[1]
    try:
        target = float(event["target_fraction"])
        observed = float(event["observed_fraction"])
    except (KeyError, TypeError, ValueError):
        return False
    expected = SECOND_FRACTIONS[arm]
    return bool(
        target == expected
        and expected <= observed <= SECOND_RESET_LATEST[arm]
        and event.get("timing_action") == "fixed"
    )


def _archive_action_exact(row: dict) -> bool:
    events = row.get("reset_events")
    return bool(
        isinstance(events, list)
        and len(events) == 2
        and candidate_archive_matches_pre_reset_trace(row)
        and candidate_first_post_reverified(row)
        and events[1].get("restored_global_feasible") is True
        and events[1].get("params_after_hash") == events[1].get("archive_hash")
    )


def validate_result(row: dict, *, topology_seed: int, arm: str, expected: str) -> None:
    expected_fields = {
        "status": "success",
        "experiment": "EXP-049-fixed-archive-timing",
        "topology_seed": topology_seed,
        "optimizer_seed": OPTIMIZER_SEED,
        "budget_seconds": SECONDS,
        "arm": arm,
        "campaign_source_fingerprint": expected,
        "expected_source_fingerprint": expected,
    }
    checks = {
        "schema": strict_success_schema(row),
        "identity": topology_seed in TOPOLOGY_SEEDS
        and arm in ARMS
        and all(row.get(key) == value for key, value in expected_fields.items()),
        "duration": float(row.get("scored_seconds", 0.0))
        >= MIN_DURATION_FRACTION * SECONDS,
        "clock": row.get("strict_clock_valid") is True
        and row.get("clock_events") == CLOCK_SEQUENCE,
        "archive": _archive_trace_exact(row),
        "first_crossing": first_reset_at_first_crossing(row),
        "first_archive": first_reset_archive_exact(row),
        "first_post": first_reset_first_post_matches_next_trace(row),
        "all_posts": all_reset_posts_match_trace(row),
        "state": full_state_reinitialized(row),
        "archive_action": _archive_action_exact(row),
        "second_timing": second_timing_exact(row),
    }
    if not all(checks.values()):
        raise RuntimeError(f"EXP-049 evidence invalid: {checks}")
