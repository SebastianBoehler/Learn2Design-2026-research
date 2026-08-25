from __future__ import annotations

import json
from pathlib import Path

import pytest

from lab.experiments.exp067.policy import choose_action
from lab.experiments.exp067.preregister import write_preregistration
from lab.experiments.exp067.protocol import ARCHIVE_RESET, ROLE_PRIOR_RESCUE, SOURCE_FINGERPRINT


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("value", "available", "expected"),
    [
        (0.1, True, ROLE_PRIOR_RESCUE),
        (0.0, True, ARCHIVE_RESET),
        (-0.1, True, ARCHIVE_RESET),
        (None, True, ARCHIVE_RESET),
        (float("nan"), True, ARCHIVE_RESET),
        (float("inf"), True, ARCHIVE_RESET),
        (True, True, ARCHIVE_RESET),
        (0.1, False, ARCHIVE_RESET),
        (0.1, "invalid", ARCHIVE_RESET),
        (0.1, 1, ARCHIVE_RESET),
        (10**1000, True, ARCHIVE_RESET),
    ],
)
def test_policy_is_positive_only_and_fail_safe(value: object, available: object, expected: str) -> None:
    assert choose_action(value, rescue_available=available) == expected


def test_preregistration_is_deterministic_zero_eval(tmp_path: Path) -> None:
    left, right = tmp_path / "left.json", tmp_path / "right.json"

    write_preregistration(ROOT, left)
    write_preregistration(ROOT, right)

    assert left.read_bytes() == right.read_bytes()
    payload = json.loads(left.read_text())
    assert payload["objective_evaluations"] == 0
    assert payload["promotion_authorized"] is False
    assert payload["development_score"]["correct_or_conservative_tie"] == 5


def test_preregistration_preserves_the_frozen_contract(tmp_path: Path) -> None:
    output = tmp_path / "preregistration.json"
    write_preregistration(ROOT, output)
    payload = json.loads(output.read_text())

    assert payload["timestamp_policy"] == "deterministic-no-wall-clock-field"
    assert payload["source_evidence"]["source_fingerprint"] == SOURCE_FINGERPRINT
    assert payload["allowed_input_features"] == ["raw_gradient_update_cosine"]
    assert payload["development_score"]["topology_count"] == 5
    assert len(payload["development_rows"]) == 5
    assert all(len(row["input_row_sha256"]) == 64 for row in payload["development_rows"])
    assert payload["posthoc_status"] == "posthoc-unvalidated-hypothesis"
    assert payload["promotion_authorized"] is False
    assert "archive tail produced 1/955" in payload["tie_and_feasibility_caveat"]["topology_177"]
    gates = payload["data_volume_gates"]
    assert gates["do_not_fit_selector"]["if_primary_topology_labels_below"] == 20
    assert gates["do_not_fit_selector"]["or_wins_for_either_action_below"] == 5
    assert gates["xgboost_challenger_eligibility"]["approximate_independent_topology_groups"] == 100
