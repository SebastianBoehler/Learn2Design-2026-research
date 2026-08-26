from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

import pytest

from lab.experiments.exp067.policy import choose_action
from lab.experiments.exp067.preregister import (
    build_snapshot_preregistration,
    preregistration_bytes,
    write_preregistration,
)
from lab.experiments.exp067.protocol import ARCHIVE_RESET, ROLE_PRIOR_RESCUE, SOURCE_FINGERPRINT
from lab.tests.exp067_test_data import copy_exp065_sources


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
    repo = tmp_path / "repo"
    copy_exp065_sources(repo)

    write_preregistration(repo, left)
    write_preregistration(repo, right)

    assert left.read_bytes() == right.read_bytes()
    payload = json.loads(left.read_text())
    assert payload["objective_evaluations"] == 0
    assert payload["promotion_authorized"] is False
    assert payload["development_score"]["correct_or_conservative_tie"] == 5


def test_preregistration_preserves_the_frozen_contract(tmp_path: Path) -> None:
    payload = build_snapshot_preregistration(ROOT)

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


def test_frozen_preregistration_matches_the_canonical_builder_and_manifest(
) -> None:
    archive_path = ROOT / "research_artifact/evidence/raw_snapshot.zip"
    member = "run_data/exp067_policy_hypothesis/preregistration.json"
    with zipfile.ZipFile(archive_path) as archive:
        embedded = archive.read(member)
    manifest = json.loads(
        (ROOT / "research_artifact/evidence/manifest.json").read_text()
    )
    entry = next(item for item in manifest["members"] if item["path"] == member)

    fresh = preregistration_bytes(build_snapshot_preregistration(ROOT))
    assert fresh == embedded
    assert entry["bytes"] == len(embedded)
    assert entry["sha256"] == hashlib.sha256(embedded).hexdigest()
    assert manifest["archive_sha256"] == hashlib.sha256(archive_path.read_bytes()).hexdigest()
