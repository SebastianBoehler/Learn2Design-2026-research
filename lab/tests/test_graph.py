from __future__ import annotations

from pathlib import Path
import zipfile

import pytest

from lab.analysis.graph import build_graph, render_mermaid, validate_catalog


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
        "edges": [
            {"source": "EXP-001", "target": "SUB-2", "relation": "promoted_to"}
        ],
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
    assert graph["edges"] == [
        {"source": "EXP-001", "target": "SUB-2", "relation": "promoted_to"}
    ]
    first = render_mermaid(graph)
    second = render_mermaid(graph)
    assert first == second
    assert 'EXP_001["EXP-001: Control\\npassed"]' in first
    assert 'EXP_001 -->|promoted_to| SUB_2' in first
