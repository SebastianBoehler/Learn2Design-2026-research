from __future__ import annotations

from pathlib import Path

import pytest

from lab.experiments.exp067.evidence import EvidenceError, load_exp065_evidence
from lab.tests.exp067_test_data import copy_exp065_sources, replace_json_value


RESULTS = Path("run_data/exp065_role_prior_action_labels/results")


def _row(root: Path, seed: int, filename: str) -> Path:
    return root / RESULTS / f"topology{seed}/optimizer65101" / filename


@pytest.mark.parametrize("value", [1, False, 0.0])
def test_preclock_evaluation_count_must_be_exact_integer_zero(
    tmp_path: Path, value: object
) -> None:
    copy_exp065_sources(tmp_path)
    replace_json_value(
        _row(tmp_path, 173, "prefix.json"), ("preclock_eval_count",), value
    )

    with pytest.raises(EvidenceError, match="preclock_eval_count"):
        load_exp065_evidence(tmp_path)


@pytest.mark.parametrize(
    ("filename", "clock_events"),
    [
        (
            "prefix.json",
            ["objective_warmup", "scored_prefix", "start_logging", "fork_serialized"],
        ),
        (
            "tail-archive-reset.json",
            ["objective_warmup", "start_logging", "action_replay", "scored_tail"],
        ),
        ("tail-role-prior-rescue.json", "objective_warmup"),
    ],
)
def test_clock_events_must_match_the_exact_ordered_stage_sequence(
    tmp_path: Path, filename: str, clock_events: object
) -> None:
    copy_exp065_sources(tmp_path)
    replace_json_value(_row(tmp_path, 173, filename), ("clock_events",), clock_events)

    with pytest.raises(EvidenceError, match="clock_events"):
        load_exp065_evidence(tmp_path)


def test_every_tail_must_literally_retain_the_inherited_archive(
    tmp_path: Path,
) -> None:
    copy_exp065_sources(tmp_path)
    replace_json_value(
        _row(tmp_path, 177, "tail-role-prior-rescue.json"),
        ("retained_feasible_archive",),
        False,
    )

    with pytest.raises(EvidenceError, match="retained_feasible_archive"):
        load_exp065_evidence(tmp_path)


def test_paired_actions_must_share_replayed_source_hashes(tmp_path: Path) -> None:
    copy_exp065_sources(tmp_path)
    replace_json_value(
        _row(tmp_path, 173, "tail-role-prior-rescue.json"),
        ("action_replay", "inherited_archive_params_hash"),
        "a" * 64,
    )

    with pytest.raises(EvidenceError, match="paired action replay"):
        load_exp065_evidence(tmp_path)


@pytest.mark.parametrize("value", [None, [], "malformed"])
def test_action_replay_must_be_a_mapping(tmp_path: Path, value: object) -> None:
    copy_exp065_sources(tmp_path)
    replace_json_value(
        _row(tmp_path, 173, "tail-archive-reset.json"), ("action_replay",), value
    )

    with pytest.raises(EvidenceError, match="action_replay"):
        load_exp065_evidence(tmp_path)


@pytest.mark.parametrize(
    ("filename", "fields", "value", "message"),
    [
        (
            "tail-archive-reset.json",
            ("action_replay", "start_params_hash"),
            "b" * 64,
            "archive replay",
        ),
        (
            "tail-role-prior-rescue.json",
            ("action_replay", "base_hash"),
            "c" * 64,
            "rescue replay hash pair",
        ),
        (
            "tail-role-prior-rescue.json",
            ("action_replay", "start_params_hash"),
            "bad",
            "SHA-256",
        ),
        (
            "tail-role-prior-rescue.json",
            ("action_replay", "updated_count"),
            True,
            "updated_count",
        ),
        (
            "tail-role-prior-rescue.json",
            ("action_replay", "updated_fraction"),
            0.5,
            "updated_fraction",
        ),
        (
            "tail-role-prior-rescue.json",
            ("action_replay", "saturation", "candidate_fraction"),
            0.5,
            "candidate_fraction",
        ),
    ],
)
def test_action_specific_replay_invariants_fail_closed(
    tmp_path: Path,
    filename: str,
    fields: tuple[str, ...],
    value: object,
    message: str,
) -> None:
    copy_exp065_sources(tmp_path)
    replace_json_value(_row(tmp_path, 173, filename), fields, value)

    with pytest.raises(EvidenceError, match=message):
        load_exp065_evidence(tmp_path)
