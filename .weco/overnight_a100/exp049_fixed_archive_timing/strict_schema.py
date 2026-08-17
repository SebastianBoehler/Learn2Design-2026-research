"""Non-coercive raw JSON schema checks for EXP-049 evidence."""

from __future__ import annotations

import math


def _number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _integer(value) -> bool:
    return type(value) is int


def _boolean(value) -> bool:
    return type(value) is bool


def _text(value) -> bool:
    return type(value) is str and bool(value)


def _optional_number(value) -> bool:
    return value is None or _number(value)


def _optional_text(value) -> bool:
    return value is None or _text(value)


def _reset_event(event: dict, ordinal: int) -> bool:
    return bool(
        type(event) is dict
        and event.get("ordinal") == ordinal
        and _number(event.get("target_fraction"))
        and _number(event.get("observed_fraction"))
        and event.get("timing_action") == "fixed"
        and _boolean(event.get("restored_global_feasible"))
        and _text(event.get("params_before_hash"))
        and _text(event.get("params_after_hash"))
        and _optional_number(event.get("archive_loss"))
        and _optional_text(event.get("archive_hash"))
        and _text(event.get("optimizer_state_before_hash"))
        and _text(event.get("optimizer_state_after_hash"))
        and _text(event.get("optimizer_state_fresh_hash"))
        and _boolean(event.get("optimizer_state_fully_reset"))
        and _number(event.get("first_post_reset_loss"))
        and _boolean(event.get("first_post_reset_feasible"))
        and _text(event.get("first_post_reset_params_hash"))
        and _integer(event.get("first_post_reset_eval_index"))
        and _number(event.get("first_post_reset_elapsed"))
        and (
            event.get("first_post_reset_matches_archive") is None
            or _boolean(event.get("first_post_reset_matches_archive"))
        )
    )


def _trace_row(item: dict) -> bool:
    return bool(
        type(item) is dict
        and _integer(item.get("eval_index"))
        and _number(item.get("elapsed"))
        and _number(item.get("raw_loss"))
        and _boolean(item.get("raw_feasible_flag"))
        and _boolean(item.get("feasible"))
        and _optional_number(item.get("best_feasible_loss"))
        and _optional_text(item.get("archive_hash"))
        and _text(item.get("params_hash"))
    )


def strict_success_schema(row: dict) -> bool:
    events = row.get("reset_events")
    trace = row.get("diagnostic_trace")
    return bool(
        type(row) is dict
        and row.get("status") == "success"
        and _integer(row.get("topology_seed"))
        and _integer(row.get("optimizer_seed"))
        and _integer(row.get("budget_seconds"))
        and _text(row.get("arm"))
        and _text(row.get("campaign_source_fingerprint"))
        and _text(row.get("expected_source_fingerprint"))
        and _text(row.get("base_hash"))
        and _number(row.get("best_feasible_loss"))
        and _number(row.get("archive_best_feasible_loss"))
        and _text(row.get("archive_hash"))
        and _boolean(row.get("retained_finite_feasible"))
        and _boolean(row.get("archive_matches_history"))
        and _boolean(row.get("strict_clock_valid"))
        and type(row.get("clock_events")) is list
        and all(type(value) is str for value in row["clock_events"])
        and _number(row.get("learning_rate"))
        and _integer(row.get("eval_count"))
        and _number(row.get("feasible_fraction"))
        and _number(row.get("scored_seconds"))
        and _number(row.get("wall_seconds"))
        and _number(row.get("evals_per_scored_second"))
        and type(events) is list
        and len(events) == 2
        and _reset_event(events[0], 1)
        and _reset_event(events[1], 2)
        and type(trace) is list
        and bool(trace)
        and all(_trace_row(item) for item in trace)
    )


def strict_failure_schema(row: dict) -> bool:
    return bool(
        type(row) is dict
        and row.get("status") == "failed"
        and _integer(row.get("topology_seed"))
        and _integer(row.get("optimizer_seed"))
        and _integer(row.get("budget_seconds"))
        and _text(row.get("arm"))
        and _text(row.get("campaign_source_fingerprint"))
        and _text(row.get("expected_source_fingerprint"))
        and _text(row.get("error_type"))
        and type(row.get("error")) is str
    )
