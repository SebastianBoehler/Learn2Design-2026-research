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


def test_loads_five_independent_action_labels() -> None:
    evidence = load_exp065_evidence(ROOT)

    assert evidence["source_fingerprint"] == SOURCE_FINGERPRINT
    assert evidence["completed_stage_count"] == 15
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
    assert row["archive_feasible_fraction"] == 0.0010471204188481676
    assert row["rescue_feasible_fraction"] == 0.0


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
