"""Fail-closed validation for EXP-069 authoritative rows."""

from __future__ import annotations

import math

from lab.active_trajectory.protocol import ACTIONS, ARCHIVE_RESET, ROLE_PRIOR_RESCUE

from .protocol import (
    ARTIFACT_SHA256,
    DATASET_SHA256,
    EXPERIMENT,
    MINIMUM_SCORED_FRACTION,
    OPTIMIZER_SEED,
    PREFIX_SECONDS,
    TOTAL_SECONDS,
    TAIL_SECONDS,
    TOPOLOGY_SEEDS,
)


ACTION_TARGET_SECONDS = 240.0
BOUNDARY_TOLERANCE = 1e-6
CLOCK_CONSERVATION_TOLERANCE_SECONDS = 1e-3
ACTION_TRANSITION_OVERHEAD_LIMIT_SECONDS = 0.1


def _finite(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a finite number")
    converted = float(value)
    if not math.isfinite(converted):
        raise ValueError(f"{field} must be a finite number")
    return converted


def _sha(value: object, field: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
        raise ValueError(f"{field} must be lowercase SHA-256")
    return value


def _common(row: dict, *, seed: int, stage: str, arm: str | None) -> None:
    expected = {
        "experiment": EXPERIMENT,
        "topology_seed": seed,
        "optimizer_seed": OPTIMIZER_SEED,
        "artifact_sha256": ARTIFACT_SHA256,
        "dataset_sha256": DATASET_SHA256,
        "stage": stage,
        "arm": arm,
        "prefix_seconds": PREFIX_SECONDS,
        "tail_seconds": None if stage == "prefix" else TAIL_SECONDS,
    }
    for field, value in expected.items():
        if row.get(field) != value:
            raise ValueError(f"row {field} mismatch")
    _sha(row.get("campaign_source_fingerprint"), "campaign_source_fingerprint")
    _sha(row.get("base_hash"), "base_hash")
    _sha(row.get("fork_state_fingerprint"), "fork_state_fingerprint")
    if row.get("status") != "success" or row.get("strict_clock_ok") is not True:
        raise ValueError("row must be a successful strict-clock result")
    if isinstance(row.get("preclock_eval_count"), bool) or row.get("preclock_eval_count") != 0:
        raise ValueError("preclock_eval_count must be integer zero")
    _finite(row.get("best_feasible_loss"), "best_feasible_loss")
    scored = _finite(row.get("scored_seconds"), "scored_seconds")
    allocated = PREFIX_SECONDS if stage == "prefix" else TAIL_SECONDS
    if scored < MINIMUM_SCORED_FRACTION * allocated:
        raise ValueError("scored_seconds is below the frozen minimum")


def validate_tail_replay(row: dict, arm: str) -> None:
    if row.get("retained_feasible_archive") is not True:
        raise ValueError("tail did not retain the feasible archive")
    exploration = _finite(row.get("exploration_fraction"), "exploration_fraction")
    refinement = _finite(row.get("terminal_refinement_fraction"), "terminal_refinement_fraction")
    scheduled_exploration = _finite(
        row.get("scheduled_exploration_fraction"), "scheduled_exploration_fraction"
    )
    scheduled_refinement = _finite(
        row.get("scheduled_terminal_refinement_fraction"),
        "scheduled_terminal_refinement_fraction",
    )
    if (
        abs(scheduled_exploration - 0.4) > BOUNDARY_TOLERANCE
        or abs(scheduled_refinement - 0.4) > BOUNDARY_TOLERANCE
    ):
        raise ValueError("tail violated the frozen scheduled 40/60 shares")
    if exploration < 0 or refinement < 0:
        raise ValueError("tail violated the frozen 40/60 schedule")
    scored = _finite(row.get("scored_seconds"), "scored_seconds")
    measured = (exploration + refinement) * TOTAL_SECONDS
    if abs(measured - scored) > CLOCK_CONSERVATION_TOLERANCE_SECONDS:
        raise ValueError("measured phases do not conserve the scored tail clock")
    actual = exploration * TOTAL_SECONDS
    if actual > ACTION_TARGET_SECONDS + BOUNDARY_TOLERANCE:
        boundary = row.get("exploration_boundary")
        if not isinstance(boundary, dict):
            raise ValueError("atomic action-boundary evidence is required")
        target = _finite(boundary.get("target_seconds"), "exploration_boundary.target_seconds")
        recorded_actual = _finite(
            boundary.get("actual_seconds"), "exploration_boundary.actual_seconds"
        )
        overshoot = _finite(
            boundary.get("overshoot_seconds"), "exploration_boundary.overshoot_seconds"
        )
        started = _finite(
            boundary.get("evaluation_started_seconds"),
            "exploration_boundary.evaluation_started_seconds",
        )
        finished = _finite(
            boundary.get("evaluation_finished_seconds"),
            "exploration_boundary.evaluation_finished_seconds",
        )
        transition_overhead = actual - finished
        if not (
            -BOUNDARY_TOLERANCE
            <= transition_overhead
            <= ACTION_TRANSITION_OVERHEAD_LIMIT_SECONDS
        ):
            raise ValueError("action transition overhead exceeded its frozen limit")
        if not (
            abs(target - ACTION_TARGET_SECONDS) <= BOUNDARY_TOLERANCE
            and abs(recorded_actual - finished) <= BOUNDARY_TOLERANCE
            and abs(overshoot - (finished - target)) <= BOUNDARY_TOLERANCE
            and 0 <= started < target < finished
            and overshoot <= finished - started + BOUNDARY_TOLERANCE
        ):
            raise ValueError("invalid atomic action-boundary evidence")
    if not isinstance(row.get("decision_records"), list):
        raise ValueError("decision_records must be a list")
    replay = row.get("action_replay")
    if not isinstance(replay, dict):
        raise ValueError("action_replay must be a mapping")
    for field in ("source_current_params_hash", "inherited_archive_params_hash", "start_params_hash"):
        _sha(replay.get(field), f"action_replay.{field}")
    updated = replay.get("updated_count")
    if isinstance(updated, bool) or not isinstance(updated, int) or updated < 0:
        raise ValueError("action_replay.updated_count must be a nonnegative integer")
    if arm == ARCHIVE_RESET and (
        updated != 0
        or replay["start_params_hash"] != replay["inherited_archive_params_hash"]
    ):
        raise ValueError("archive-reset replay mismatch")
    if arm == ROLE_PRIOR_RESCUE and (
        updated <= 0 or replay["start_params_hash"] == replay["source_current_params_hash"]
    ):
        raise ValueError("role-prior-rescue replay mismatch")


def validate_campaign_rows(prefixes: list[dict], tails: list[dict]) -> None:
    """Require exactly one complete common-state four-arm group per topology."""
    if len(prefixes) != len(TOPOLOGY_SEEDS) or len(tails) != len(TOPOLOGY_SEEDS) * len(ACTIONS):
        raise ValueError("campaign row count differs from the frozen matrix")
    prefix_by_seed = {row.get("topology_seed"): row for row in prefixes}
    tail_by_key = {(row.get("topology_seed"), row.get("arm")): row for row in tails}
    if set(prefix_by_seed) != set(TOPOLOGY_SEEDS) or len(prefix_by_seed) != len(prefixes):
        raise ValueError("prefix topology matrix is incomplete or duplicated")
    expected_keys = {(seed, arm) for seed in TOPOLOGY_SEEDS for arm in ACTIONS}
    if set(tail_by_key) != expected_keys or len(tail_by_key) != len(tails):
        raise ValueError("tail topology/action matrix is incomplete or duplicated")
    sources = set()
    for seed in TOPOLOGY_SEEDS:
        prefix = prefix_by_seed[seed]
        _common(prefix, seed=seed, stage="prefix", arm=None)
        sources.add(prefix["campaign_source_fingerprint"])
        for arm in ACTIONS:
            tail = tail_by_key[(seed, arm)]
            _common(tail, seed=seed, stage="tail", arm=arm)
            validate_tail_replay(tail, arm)
            for field in ("campaign_source_fingerprint", "base_hash", "fork_state_fingerprint"):
                if tail[field] != prefix[field]:
                    raise ValueError(f"paired {field} mismatch")
    if len(sources) != 1:
        raise ValueError("campaign contains multiple source fingerprints")
