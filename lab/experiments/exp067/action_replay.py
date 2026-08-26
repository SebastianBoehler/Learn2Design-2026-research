"""Validate only the provenance invariants frozen in EXP-065 replay JSON."""

from __future__ import annotations

from typing import Any, Mapping

from .errors import EvidenceError
from .validation import bounded, is_exact_int, is_sha256, require_count, require_count_fraction


ARCHIVE_HASH_FIELDS = (
    "inherited_archive_params_hash",
    "source_current_params_hash",
    "start_params_hash",
)
RESCUE_HASH_FIELDS = (
    "base_hash",
    "candidate_params_hash",
    "current_params_hash",
    "inherited_archive_params_hash",
    "initial_params_hash",
    "source_current_params_hash",
    "start_params_hash",
)


def require_paired_action_replay(
    prefix: Mapping[str, Any],
    archive: Mapping[str, Any],
    rescue: Mapping[str, Any],
    seed: int,
) -> None:
    """Check frozen hash/count provenance without claiming array-level replay."""
    archive_replay = _replay_mapping(archive, "archive")
    rescue_replay = _replay_mapping(rescue, "rescue")
    _require_hash_fields(archive_replay, ARCHIVE_HASH_FIELDS, "archive")
    _require_hash_fields(rescue_replay, RESCUE_HASH_FIELDS, "rescue")

    for field in ("inherited_archive_params_hash", "source_current_params_hash"):
        if archive_replay[field] != rescue_replay[field]:
            raise EvidenceError(
                f"topology {seed} paired action replay {field} identity mismatch"
            )

    if archive_replay["start_params_hash"] != archive_replay["inherited_archive_params_hash"]:
        raise EvidenceError("archive replay must start from the inherited archive")
    if not is_exact_int(archive_replay.get("updated_count"), 0):
        raise EvidenceError("archive replay updated_count must be exact integer zero")
    if bounded(archive_replay.get("updated_fraction"), "archive replay updated_fraction", 0.0, 1.0) != 0.0:
        raise EvidenceError("archive replay updated_fraction must be zero")

    if rescue_replay["base_hash"] != rescue_replay["current_params_hash"]:
        raise EvidenceError("rescue replay hash pair base/current mismatch")
    if rescue_replay["candidate_params_hash"] != rescue_replay["initial_params_hash"]:
        raise EvidenceError("rescue replay hash pair candidate/initial mismatch")
    _require_rescue_counts(prefix, rescue_replay)


def _replay_mapping(row: Mapping[str, Any], action: str) -> Mapping[str, Any]:
    if row.get("retained_feasible_archive") is not True:
        raise EvidenceError(f"{action} retained_feasible_archive must be literal true")
    replay = row.get("action_replay")
    if not isinstance(replay, Mapping):
        raise EvidenceError(f"{action} action_replay must be a mapping")
    return replay


def _require_hash_fields(
    replay: Mapping[str, Any], fields: tuple[str, ...], action: str
) -> None:
    for field in fields:
        if not is_sha256(replay.get(field)):
            raise EvidenceError(f"{action} action_replay {field} must be lowercase SHA-256")


def _require_rescue_counts(
    prefix: Mapping[str, Any], replay: Mapping[str, Any]
) -> None:
    features = prefix.get("fork_features")
    if not isinstance(features, Mapping):
        raise EvidenceError("rescue replay requires prefix fork_features")
    parameter_count = features.get("parameter_count")
    if (
        isinstance(parameter_count, bool)
        or not isinstance(parameter_count, int)
        or parameter_count <= 0
    ):
        raise EvidenceError("rescue replay parameter_count must be a positive integer")

    authorized = require_count(
        replay.get("authorized_count"), "rescue replay authorized_count", maximum=parameter_count
    )
    updated = require_count(
        replay.get("updated_count"), "rescue replay updated_count", maximum=parameter_count
    )
    if authorized != updated:
        raise EvidenceError("rescue replay authorized_count must equal updated_count")
    updated_fraction = require_count_fraction(
        updated, replay.get("updated_fraction"), parameter_count, "rescue replay updated"
    )
    if features.get("confident_role_fraction") != updated_fraction:
        raise EvidenceError("rescue replay updated_fraction must match the frozen role fraction")

    saturation = replay.get("saturation")
    if not isinstance(saturation, Mapping):
        raise EvidenceError("rescue replay saturation must be a mapping")
    for label in ("candidate", "current"):
        require_count_fraction(
            saturation.get(f"{label}_count"),
            saturation.get(f"{label}_fraction"),
            parameter_count,
            f"rescue replay {label}",
        )
    candidate_count = saturation.get("candidate_count")
    require_count(
        saturation.get("new_count"),
        "rescue replay new_count",
        maximum=candidate_count,
    )
