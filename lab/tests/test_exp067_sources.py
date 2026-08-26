from __future__ import annotations

from pathlib import Path

import pytest

from lab.experiments.exp067 import evidence as evidence_module
from lab.experiments.exp067.evidence import EvidenceError
from lab.tests.exp067_test_data import ROOT, copy_exp065_sources


def test_explicit_snapshot_loader_reads_the_tracked_raw_archive() -> None:
    loader = getattr(evidence_module, "load_exp065_snapshot_evidence", None)
    assert callable(loader), "archive-backed EXP-065 loader is missing"

    evidence = loader(ROOT)

    assert evidence["topology_seeds"] == [173, 174, 175, 176, 177]
    assert evidence["rows"][-1]["rescue_feasible_eval_count"] == 0


def test_snapshot_loader_never_falls_back_to_ambient_filesystem_raw(
    tmp_path: Path,
) -> None:
    copy_exp065_sources(tmp_path)
    loader = getattr(evidence_module, "load_exp065_snapshot_evidence", None)
    assert callable(loader), "archive-backed EXP-065 loader is missing"

    with pytest.raises(EvidenceError, match="raw_snapshot.zip"):
        loader(tmp_path)
