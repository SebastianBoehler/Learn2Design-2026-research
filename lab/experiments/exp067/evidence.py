"""Fail-closed, topology-level evidence view of the frozen EXP-065 campaign."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping

from .protocol import (
    ARCHIVE_RESET,
    ARMS,
    COMPLETED_STAGE_COUNT,
    OPTIMIZER_SEED,
    PREFIX_SECONDS,
    ROLE_PRIOR_RESCUE,
    SOURCE_EXPERIMENT,
    SOURCE_FINGERPRINT,
    TAIL_SECONDS,
    TOPOLOGY_SEEDS,
)


class EvidenceError(ValueError):
    """Raised when a frozen EXP-065 input no longer proves the required identity."""


def required_source_paths(repo_root: Path) -> tuple[Path, ...]:
    """Return every JSON input needed for the canonical evidence view."""
    root = Path(repo_root).resolve()
    campaign_root = root / "run_data" / "exp065_role_prior_action_labels"
    paths = [
        campaign_root / "campaign.json",
        campaign_root / "campaign-progress.json",
        campaign_root / "wave_a_summary.json",
    ]
    for seed in TOPOLOGY_SEEDS:
        result_root = campaign_root / "results" / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}"
        paths.extend(
            (
                result_root / "prefix.json",
                result_root / f"tail-{ARCHIVE_RESET}.json",
                result_root / f"tail-{ROLE_PRIOR_RESCUE}.json",
            )
        )
    return tuple(paths)


def load_exp065_evidence(repo_root: Path) -> dict[str, object]:
    """Load only the exact paired EXP-065 rows, rejecting any identity drift."""
    root = Path(repo_root).resolve()
    campaign, progress, summary = _read_campaign_files(root)
    _require_campaign_identity(campaign, progress, summary)
    rows = tuple(_load_pair(root, seed) for seed in TOPOLOGY_SEEDS)
    _require_summary_matches_rows(summary, rows)
    return _canonical_evidence(rows, completed_stage_count=COMPLETED_STAGE_COUNT)


def _read_campaign_files(root: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    campaign_root = root / "run_data" / "exp065_role_prior_action_labels"
    return (
        _read_json(campaign_root / "campaign.json"),
        _read_json(campaign_root / "campaign-progress.json"),
        _read_json(campaign_root / "wave_a_summary.json"),
    )


def _read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise EvidenceError(f"required evidence file is unreadable: {path}") from error
    if not isinstance(payload, dict):
        raise EvidenceError(f"evidence payload must be an object: {path}")
    return payload


def _require_campaign_identity(
    campaign: Mapping[str, Any], progress: Mapping[str, Any], summary: Mapping[str, Any]
) -> None:
    if campaign.get("status") != "complete":
        raise EvidenceError("campaign status must be complete")
    _require_source_fingerprint(campaign.get("source_fingerprint"), "campaign")
    if campaign.get("wave_a_gate") != summary:
        raise EvidenceError("campaign gate does not match the frozen summary")
    stages = progress.get("stages")
    if not isinstance(stages, list) or len(stages) != COMPLETED_STAGE_COUNT:
        raise EvidenceError(f"campaign must contain {COMPLETED_STAGE_COUNT} synced stages")
    expected = {(seed, "prefix", None) for seed in TOPOLOGY_SEEDS}
    expected |= {(seed, "tail", arm) for seed in TOPOLOGY_SEEDS for arm in ARMS}
    actual: set[tuple[int, str, str | None]] = set()
    for stage in stages:
        if not isinstance(stage, dict) or stage.get("status") != "synced":
            raise EvidenceError("campaign stages must be synced")
        _require_source_fingerprint(stage.get("source_fingerprint"), "campaign stage")
        seed, kind, arm = stage.get("topology_seed"), stage.get("stage"), stage.get("arm")
        if (
            isinstance(seed, bool)
            or not isinstance(seed, int)
            or not isinstance(kind, str)
            or (arm is not None and not isinstance(arm, str))
        ):
            raise EvidenceError("campaign stage identity is malformed")
        actual.add((seed, kind, arm))
    if actual != expected or len(actual) != COMPLETED_STAGE_COUNT:
        raise EvidenceError("campaign stages do not form the exact paired matrix")
    pairs = summary.get("pairs")
    if not isinstance(pairs, list) or len(pairs) != len(TOPOLOGY_SEEDS):
        raise EvidenceError("summary must contain exactly five topology pairs")


def _load_pair(root: Path, seed: int) -> dict[str, object]:
    result_root = (
        root / "run_data" / "exp065_role_prior_action_labels" / "results" / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}"
    )
    prefix = _read_json(result_root / "prefix.json")
    archive = _read_json(result_root / f"tail-{ARCHIVE_RESET}.json")
    rescue = _read_json(result_root / f"tail-{ROLE_PRIOR_RESCUE}.json")
    _require_prefix(prefix, seed)
    _require_tail(archive, seed, ARCHIVE_RESET)
    _require_tail(rescue, seed, ROLE_PRIOR_RESCUE)
    _require_shared_fork(prefix, archive, rescue, seed)
    fork_features = prefix.get("fork_features")
    if not isinstance(fork_features, Mapping):
        raise EvidenceError("raw cosine is missing from the fork features")
    raw_cosine = _finite(fork_features.get("fork_gradient_update_cosine"), "raw cosine")
    archive_loss = _finite(archive.get("best_feasible_loss"), "archive best feasible loss")
    rescue_loss = _finite(rescue.get("best_feasible_loss"), "rescue best feasible loss")
    return {
        "topology_seed": seed,
        "optimizer_seed": OPTIMIZER_SEED,
        "base_hash": prefix["base_hash"],
        "fork_state_fingerprint": prefix["fork_state_fingerprint"],
        "raw_gradient_update_cosine": raw_cosine,
        "descent_alignment": -raw_cosine,
        "prefix_best_feasible_loss": _finite(prefix.get("best_feasible_loss"), "prefix best feasible loss"),
        "archive_best_feasible_loss": archive_loss,
        "rescue_best_feasible_loss": rescue_loss,
        "archive_feasible_fraction": _finite(archive.get("feasible_fraction"), "archive feasible fraction"),
        "rescue_feasible_fraction": _finite(rescue.get("feasible_fraction"), "rescue feasible fraction"),
        "delta": rescue_loss - archive_loss,
        "development_label": _label(archive_loss, rescue_loss),
    }


def _require_prefix(row: Mapping[str, Any], seed: int) -> None:
    _require_row_identity(row, seed, "prefix", None)
    if row.get("prefix_seconds") != PREFIX_SECONDS or row.get("tail_seconds") is not None:
        raise EvidenceError("prefix clock identity mismatch")
    _finite(row.get("best_feasible_loss"), "prefix best feasible loss")
    _finite(row.get("feasible_fraction"), "prefix feasible fraction")


def _require_tail(row: Mapping[str, Any], seed: int, arm: str) -> None:
    _require_row_identity(row, seed, "tail", arm)
    if row.get("prefix_seconds") != PREFIX_SECONDS or row.get("tail_seconds") != TAIL_SECONDS:
        raise EvidenceError("tail clock identity mismatch")
    _finite(row.get("best_feasible_loss"), "tail best feasible loss")
    _finite(row.get("feasible_fraction"), "tail feasible fraction")


def _require_row_identity(row: Mapping[str, Any], seed: int, stage: str, arm: str | None) -> None:
    expected = {
        "experiment": SOURCE_EXPERIMENT,
        "status": "success",
        "topology_seed": seed,
        "optimizer_seed": OPTIMIZER_SEED,
        "stage": stage,
        "arm": arm,
    }
    if row.get("strict_clock_ok") is not True:
        raise EvidenceError("row strict_clock_ok identity mismatch")
    for field, value in expected.items():
        if row.get(field) != value:
            raise EvidenceError(f"row {field} identity mismatch")
    _require_source_fingerprint(row.get("campaign_source_fingerprint"), "row")
    _finite(row.get("scored_seconds"), "scored seconds")


def _require_shared_fork(
    prefix: Mapping[str, Any], archive: Mapping[str, Any], rescue: Mapping[str, Any], seed: int
) -> None:
    for field in ("base_hash", "fork_state_fingerprint"):
        values = [row.get(field) for row in (prefix, archive, rescue)]
        if not all(_is_sha256(value) for value in values) or len(set(values)) != 1:
            raise EvidenceError(f"topology {seed} {field} must match across the paired fork")
    prefix_loss = prefix.get("best_feasible_loss")
    for row in (archive, rescue):
        if row.get("fork_best_feasible_loss") != prefix_loss:
            raise EvidenceError(f"topology {seed} tail does not retain the prefix loss")


def _require_summary_matches_rows(summary: Mapping[str, Any], rows: tuple[dict[str, object], ...]) -> None:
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
    for row in rows:
        pair = by_seed[row["topology_seed"]]
        expected = {
            "archive_reset_loss": row["archive_best_feasible_loss"],
            "role_prior_rescue_loss": row["rescue_best_feasible_loss"],
            "delta": row["delta"],
            "winning_action": row["development_label"],
            "prefix_loss_floor": row["prefix_best_feasible_loss"],
        }
        if any(pair.get(field) != value for field, value in expected.items()):
            raise EvidenceError(f"summary does not match topology {row['topology_seed']} pair")
    if summary.get("deltas_role_prior_minus_archive_reset") != [row["delta"] for row in rows]:
        raise EvidenceError("summary deltas do not match paired rows")


def _canonical_evidence(rows: tuple[dict[str, object], ...], *, completed_stage_count: int) -> dict[str, object]:
    return {
        "source_experiment": SOURCE_EXPERIMENT,
        "source_fingerprint": SOURCE_FINGERPRINT,
        "completed_stage_count": completed_stage_count,
        "topology_seeds": list(TOPOLOGY_SEEDS),
        "optimizer_seed": OPTIMIZER_SEED,
        "rows": list(rows),
    }


def _require_source_fingerprint(value: object, location: str) -> None:
    if value != SOURCE_FINGERPRINT:
        raise EvidenceError(f"source fingerprint mismatch in {location}")


def _finite(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise EvidenceError(f"{field} must be finite")
    return float(value)


def _is_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(char in "0123456789abcdef" for char in value)


def _label(archive_loss: float, rescue_loss: float) -> str:
    if archive_loss == rescue_loss:
        return "tie"
    return ARCHIVE_RESET if archive_loss < rescue_loss else ROLE_PRIOR_RESCUE
