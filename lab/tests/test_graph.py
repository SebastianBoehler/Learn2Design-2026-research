from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from lab.analysis.graph import build_graph, render_mermaid, validate_catalog

ROOT = Path(__file__).resolve().parents[2]


def _catalog() -> dict:
    return {
        "schema_version": 1,
        "nodes": [
            {
                "id": "EXP-001",
                "type": "experiment",
                "title": "Control",
                "status": "passed",
                "evidence": ["evidence/control.json"],
            },
            {
                "id": "SUB-2",
                "type": "submission",
                "title": "Current submission",
                "status": "submitting",
                "current": True,
                "evidence": ["submission.json"],
            },
        ],
        "edges": [{"source": "EXP-001", "target": "SUB-2", "relation": "promoted_to"}],
    }


def test_catalog_rejects_missing_evidence(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="missing evidence"):
        validate_catalog(_catalog(), tmp_path)


def test_catalog_accepts_evidence_from_frozen_archive(tmp_path: Path) -> None:
    snapshot = tmp_path / "research_artifact/evidence/raw_snapshot.zip"
    snapshot.parent.mkdir(parents=True)
    with zipfile.ZipFile(snapshot, "w") as archive:
        archive.writestr("evidence/control.json", "{}")
    (tmp_path / "submission.json").write_text("{}")
    catalog = _catalog()
    catalog["nodes"][0]["evidence"] = ["archive:evidence/control.json"]

    validate_catalog(catalog, tmp_path)


def test_catalog_rejects_multiple_current_submissions(tmp_path: Path) -> None:
    (tmp_path / "evidence").mkdir()
    (tmp_path / "evidence/control.json").write_text("{}")
    (tmp_path / "submission.json").write_text("{}")
    catalog = _catalog()
    catalog["nodes"].append(
        {
            "id": "SUB-3",
            "type": "submission",
            "title": "Duplicate current",
            "status": "submitted",
            "current": True,
            "evidence": ["submission.json"],
        }
    )
    with pytest.raises(ValueError, match="exactly one current submission"):
        validate_catalog(catalog, tmp_path)


def test_graph_and_mermaid_are_deterministic(tmp_path: Path) -> None:
    (tmp_path / "evidence").mkdir()
    (tmp_path / "evidence/control.json").write_text("{}")
    (tmp_path / "submission.json").write_text("{}")
    catalog = _catalog()
    validate_catalog(catalog, tmp_path)
    graph = build_graph(catalog)
    assert graph["edges"] == [{"source": "EXP-001", "target": "SUB-2", "relation": "promoted_to"}]
    first = render_mermaid(graph)
    second = render_mermaid(graph)
    assert first == second
    assert 'EXP_001["EXP-001: Control\\npassed"]' in first
    assert "EXP_001 -->|promoted_to| SUB_2" in first


def test_current_procedural_nodes_use_frozen_raw_evidence() -> None:
    catalog = json.loads((ROOT / "research_artifact/catalog/experiments.json").read_text())
    nodes = {node["id"]: node for node in catalog["nodes"]}
    audited_fingerprint = "1e7020f1a785f2383b285073869833df89612e87190d75d335a341a1c66cd641"
    executed_fingerprint = "32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405"

    assert nodes["EXP-063"]["status"] == ("completed-zero-evaluation-protocol-audit-earlier-fingerprint")
    assert nodes["EXP-063"]["audited_source_fingerprint"] == audited_fingerprint
    assert nodes["EXP-063"]["executed_source_fingerprint"] == executed_fingerprint

    expected = {
        "EXP-063": "run_data/exp063_action_label_audit/preregistration.json",
        "EXP-064": "run_data/exp064_h100_probe/attempts/jqqucgqowxxbbj/probe.json",
        "EXP-066": "run_data/exp065_role_prior_action_labels/campaign.json",
    }
    with zipfile.ZipFile(ROOT / "research_artifact/evidence/raw_snapshot.zip") as archive:
        members = set(archive.namelist())
    for experiment, relative in expected.items():
        assert nodes[experiment]["evidence"] == [f"archive:{relative}"]
        assert relative in members

    assert nodes["EXP-076"]["status"] == "failed-setup-zero-evaluation"
    assert nodes["EXP-076"]["decision"] == "no_scientific_result"
    exp076_evidence = set(nodes["EXP-076"]["evidence"])
    for relative in (
        "run_data/exp076_public_naadam/authority_audit.json",
        "run_data/exp076_public_naadam/campaign.json",
        "run_data/exp076_public_naadam/infrastructure/setup.json",
    ):
        assert f"archive:{relative}" in exp076_evidence
        assert relative in members

    assert nodes["EXP-076R"]["status"] == "rejected-frozen-gate"
    assert nodes["EXP-076R"]["decision"] == "stop_naadam_family"
    exp076r_evidence = set(nodes["EXP-076R"]["evidence"])
    for relative in (
        "run_data/exp076r_public_naadam/authority_audit.json",
        "run_data/exp076r_public_naadam/campaign.json",
        "run_data/exp076r_public_naadam/stage_a_gate.json",
        "run_data/exp076r_public_naadam/infrastructure/setup.json",
        "run_data/exp076r_public_naadam/infrastructure/runtime_probe.json",
    ):
        assert f"archive:{relative}" in exp076r_evidence
        assert relative in members

    exp065_evidence = set(nodes["EXP-065"]["evidence"])
    for relative in (
        "run_data/exp065_role_prior_action_labels/campaign.json",
        "run_data/exp065_role_prior_action_labels/campaign-progress.json",
        "run_data/exp065_role_prior_action_labels/wave_a_summary.json",
    ):
        assert f"archive:{relative}" in exp065_evidence
        assert relative in members

    validate_catalog(catalog, ROOT)
    generated_graph = json.loads((ROOT / "research_artifact/graph/experiment_graph.json").read_text())
    assert generated_graph == build_graph(catalog)
