from __future__ import annotations

import json
from pathlib import Path
import shutil

import pytest

from lab.experiments.exp067.evidence import (
    EvidenceError,
    load_exp065_evidence,
    required_source_paths,
)
from lab.experiments.exp067.protocol import ARCHIVE_RESET, ROLE_PRIOR_RESCUE, SOURCE_FINGERPRINT


ROOT = Path(__file__).resolve().parents[2]


def _copy_sources(target_root: Path) -> None:
    for source in required_source_paths(ROOT):
        target = target_root / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def _replace_json_value(path: Path, fields: tuple[str, ...], value: object) -> None:
    payload = json.loads(path.read_text())
    target = payload
    for field in fields[:-1]:
        target = target[field]
    target[fields[-1]] = value
    path.write_text(json.dumps(payload))


def test_loads_five_independent_action_labels() -> None:
    evidence = load_exp065_evidence(ROOT)

    assert evidence["source_fingerprint"] == SOURCE_FINGERPRINT
    assert evidence["completed_stage_count"] == 15
    assert evidence["prefix_seconds"] == 360
    assert evidence["tail_seconds"] == 240
    assert [row["topology_seed"] for row in evidence["rows"]] == [173, 174, 175, 176, 177]
    assert [row["development_label"] for row in evidence["rows"]] == [
        ARCHIVE_RESET,
        ROLE_PRIOR_RESCUE,
        ARCHIVE_RESET,
        ROLE_PRIOR_RESCUE,
        "tie",
    ]
    assert [row["raw_gradient_update_cosine"] for row in evidence["rows"]] == pytest.approx(
        [
            -0.3001337513397361,
            0.171286299994539,
            -0.4269641835780172,
            0.06907730677154746,
            -0.09318390895225617,
        ]
    )
    assert all(
        row["descent_alignment"] == -row["raw_gradient_update_cosine"]
        for row in evidence["rows"]
    )


def test_preserves_topology_177_feasibility_caveat() -> None:
    evidence = load_exp065_evidence(ROOT)
    row = evidence["rows"][-1]

    assert row["topology_seed"] == 177
    assert row["prefix_eval_count"] == 1423
    assert row["prefix_feasible_eval_count"] == 374
    assert row["archive_eval_count"] == 955
    assert row["archive_feasible_eval_count"] == 1
    assert row["rescue_eval_count"] == 952
    assert row["rescue_feasible_eval_count"] == 0
    assert row["archive_feasible_fraction"] == 0.0010471204188481676
    assert row["rescue_feasible_fraction"] == 0.0


@pytest.mark.parametrize(
    ("filename", "fields", "value", "message"),
    [
        ("prefix.json", ("fork_features", "fork_gradient_update_cosine"), 2.0, "raw cosine"),
        ("tail-archive-reset.json", ("feasible_fraction",), -0.25, "feasible fraction"),
        ("tail-archive-reset.json", ("feasible_fraction",), 2.0, "feasible fraction"),
        ("prefix.json", ("scored_seconds",), -1.0, "scored seconds"),
        ("prefix.json", ("scored_seconds",), 359.0, "scored seconds"),
        ("prefix.json", ("prefix_seconds",), 360.0, "prefix clock"),
        ("tail-archive-reset.json", ("tail_seconds",), 241, "tail clock"),
        (
            "prefix.json",
            ("fork_features", "fork_gradient_update_cosine"),
            10**1000,
            "raw cosine",
        ),
        ("prefix.json", ("eval_count",), 1, "feasible evaluation count"),
    ],
)
def test_semantically_invalid_numbers_fail_closed(
    tmp_path: Path,
    filename: str,
    fields: tuple[str, ...],
    value: object,
    message: str,
) -> None:
    _copy_sources(tmp_path)
    path = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101"
        / filename
    )
    _replace_json_value(path, fields, value)

    with pytest.raises(EvidenceError, match=message):
        load_exp065_evidence(tmp_path)


def test_eval_count_must_match_an_integer_feasible_count(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    archive = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology177/optimizer65101"
        / "tail-archive-reset.json"
    )
    _replace_json_value(archive, ("eval_count",), 954)

    with pytest.raises(EvidenceError, match="feasible evaluation count"):
        load_exp065_evidence(tmp_path)


def test_full_feasibility_preserves_large_integer_eval_count(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    _replace_json_value(prefix, ("eval_count",), 2**63 - 1)
    _replace_json_value(prefix, ("feasible_fraction",), 1.0)

    evidence = load_exp065_evidence(tmp_path)
    row = evidence["rows"][0]

    assert row["prefix_eval_count"] == 2**63 - 1
    assert row["prefix_feasible_eval_count"] == 2**63 - 1


def test_zero_feasibility_preserves_arbitrary_size_eval_count(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    eval_count = 10**1000
    _replace_json_value(prefix, ("eval_count",), eval_count)
    _replace_json_value(prefix, ("feasible_fraction",), 0.0)

    evidence = load_exp065_evidence(tmp_path)
    row = evidence["rows"][0]

    assert row["prefix_eval_count"] == eval_count
    assert row["prefix_feasible_eval_count"] == 0


def test_recovers_count_from_asymmetric_float_rounding_bin(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    eval_count = 2**53 + 1
    _replace_json_value(prefix, ("eval_count",), eval_count)
    _replace_json_value(prefix, ("feasible_fraction",), 0.5)

    evidence = load_exp065_evidence(tmp_path)
    row = evidence["rows"][0]

    assert row["prefix_feasible_eval_count"] == eval_count // 2 + 1


def test_identity_drift_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    payload = json.loads(prefix.read_text())
    payload["campaign_source_fingerprint"] = "drifted"
    prefix.write_text(json.dumps(payload))

    with pytest.raises(EvidenceError, match="source fingerprint"):
        load_exp065_evidence(tmp_path)


def test_malformed_geometry_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    payload = json.loads(prefix.read_text())
    payload["fork_features"] = None
    prefix.write_text(json.dumps(payload))

    with pytest.raises(EvidenceError, match="raw cosine"):
        load_exp065_evidence(tmp_path)


def test_campaign_gate_drift_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    campaign = tmp_path / "run_data/exp065_role_prior_action_labels/campaign.json"
    payload = json.loads(campaign.read_text())
    payload["wave_a_gate"]["ties"] = 0
    campaign.write_text(json.dumps(payload))

    with pytest.raises(EvidenceError, match="campaign gate"):
        load_exp065_evidence(tmp_path)


def test_numeric_strict_clock_marker_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    payload = json.loads(prefix.read_text())
    payload["strict_clock_ok"] = 1
    prefix.write_text(json.dumps(payload))

    with pytest.raises(EvidenceError, match="strict_clock_ok"):
        load_exp065_evidence(tmp_path)


def test_unhashable_stage_arm_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    progress = tmp_path / "run_data/exp065_role_prior_action_labels/campaign-progress.json"
    payload = json.loads(progress.read_text())
    payload["stages"][0]["arm"] = []
    progress.write_text(json.dumps(payload))

    with pytest.raises(EvidenceError, match="campaign stage identity"):
        load_exp065_evidence(tmp_path)


def test_unhashable_fork_hash_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    prefix = (
        tmp_path
        / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    )
    payload = json.loads(prefix.read_text())
    payload["base_hash"] = []
    prefix.write_text(json.dumps(payload))

    with pytest.raises(EvidenceError, match="base_hash"):
        load_exp065_evidence(tmp_path)


def test_unhashable_summary_seed_fails_closed(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    summary = tmp_path / "run_data/exp065_role_prior_action_labels/wave_a_summary.json"
    payload = json.loads(summary.read_text())
    payload["pairs"][0]["topology_seed"] = []
    summary.write_text(json.dumps(payload))
    campaign = tmp_path / "run_data/exp065_role_prior_action_labels/campaign.json"
    campaign_payload = json.loads(campaign.read_text())
    campaign_payload["wave_a_gate"] = payload
    campaign.write_text(json.dumps(campaign_payload))

    with pytest.raises(EvidenceError, match="summary topology"):
        load_exp065_evidence(tmp_path)
