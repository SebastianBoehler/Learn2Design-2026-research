from __future__ import annotations

from pathlib import Path

import pytest

from lab.experiments.exp067.evidence import EvidenceError, load_exp065_evidence
from lab.tests.exp067_test_data import copy_exp065_sources, replace_json_value


SUMMARY = Path("run_data/exp065_role_prior_action_labels/wave_a_summary.json")
CAMPAIGN = Path("run_data/exp065_role_prior_action_labels/campaign.json")


def _replace_summary_value(
    root: Path, fields: tuple[str | int, ...], value: object
) -> None:
    replace_json_value(root / SUMMARY, fields, value)
    replace_json_value(root / CAMPAIGN, ("wave_a_gate", *fields), value)


def test_summary_action_regrets_are_recomputed_from_pair_losses(tmp_path: Path) -> None:
    copy_exp065_sources(tmp_path)
    _replace_summary_value(
        tmp_path,
        ("pairs", 0, "action_regret", "role-prior-rescue"),
        0.0,
    )

    with pytest.raises(EvidenceError, match="action_regret"):
        load_exp065_evidence(tmp_path)


def test_summary_action_regret_rejects_boolean_zero(tmp_path: Path) -> None:
    copy_exp065_sources(tmp_path)
    _replace_summary_value(
        tmp_path,
        ("pairs", 0, "action_regret", "archive-reset"),
        False,
    )

    with pytest.raises(EvidenceError, match="action_regret"):
        load_exp065_evidence(tmp_path)


@pytest.mark.parametrize(
    "field",
    [
        "archive_reset_loss",
        "role_prior_rescue_loss",
        "delta",
        "prefix_loss_floor",
    ],
)
def test_summary_pair_numeric_fields_reject_booleans(
    tmp_path: Path, field: str
) -> None:
    copy_exp065_sources(tmp_path)
    _replace_summary_value(tmp_path, ("pairs", 4, field), False)

    with pytest.raises(EvidenceError, match="summary does not match topology 177 pair"):
        load_exp065_evidence(tmp_path)


@pytest.mark.parametrize(
    ("fields", "value", "message"),
    [
        (("deltas_role_prior_minus_archive_reset", 0), 0.5, "deltas"),
        (("deltas_role_prior_minus_archive_reset", 4), False, "deltas"),
        (("mean_delta",), 0.0, "mean_delta"),
        (("median_delta",), 1.0, "median_delta"),
        (("maximum_regression",), 0.0, "maximum_regression"),
        (("archive_reset_wins",), True, "archive_reset_wins"),
        (("role_prior_wins",), 3, "role_prior_wins"),
        (("ties",), 0, "ties"),
        (("topology_count",), 6, "topology_count"),
        (("uniform_action_lane_open",), True, "uniform_action_lane_open"),
        (("selector_data_lane_open",), False, "selector_data_lane_open"),
        (("extension_authorized",), False, "extension_authorized"),
    ],
)
def test_summary_aggregates_and_lane_flags_are_recomputed(
    tmp_path: Path,
    fields: tuple[str | int, ...],
    value: object,
    message: str,
) -> None:
    copy_exp065_sources(tmp_path)
    _replace_summary_value(tmp_path, fields, value)

    with pytest.raises(EvidenceError, match=message):
        load_exp065_evidence(tmp_path)
