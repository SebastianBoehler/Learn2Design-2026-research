"""Data corruption, missing telemetry and deterministic projection contracts."""

import json
from pathlib import Path
import numpy as np
import pytest
from concept_lab.measured_data import curve, verified
from concept_lab.measured_geometry import project_snapshots


def phase():
    return dict(
        initial_params=[[0.0, 1.0], [1.0, 0.0]],
        best={"params": [0.2, 0.3], "loss": 1.0},
        eval_count=4,
        trace=[
            dict(seconds=1.0, losses=[3.0, 0.0], feasible=[True, False]),
            dict(seconds=2.0, losses=[1.0, 2.0], feasible=[True, True]),
        ],
    )


def test_curve_preserves_feasibility_and_inherited_archive():
    p = phase()
    assert [r["archive"] for r in curve(p)] == [3.0, 1.0]
    assert [r["current"] for r in curve(p)] == [3.0, 1.0]
    assert [r["archive"] for r in curve(p, 2.0)] == [2.0, 1.0]


@pytest.mark.parametrize("change", ["clock", "shape", "count", "archive"])
def test_curve_rejects_corruption(change):
    p = phase()
    if change == "clock":
        p["trace"][1]["seconds"] = 0
    if change == "shape":
        p["trace"][1]["feasible"] = [True]
    if change == "count":
        p["eval_count"] = 1
    if change == "archive":
        p["best"]["loss"] = -10
    with pytest.raises(ValueError):
        curve(p)


def test_sparse_projection_reconstructs_saved_points_without_inventing_path():
    p = project_snapshots({"local": phase()})
    vectors = np.array([point["vector"] for point in p["points"]])
    xy = (vectors - p["center"]) @ np.asarray(p["basis"]).T
    assert np.allclose(xy, [point["xy"] for point in p["points"]])
    assert p == project_snapshots({"local": phase()})
    assert p["trajectory_available"] is False and p["gradients_available"] is False
    assert len(p["points"]) == 3 and p["points"][-1]["seconds"] == 2.0
    assert abs(sum(p["explained_variance"]) - 1) < 1e-12


def test_reject_modified_source(tmp_path):
    (tmp_path / "raw.json").write_text("{}")
    with pytest.raises(ValueError, match="hash mismatch"):
        verified(tmp_path, "raw.json", {"raw.json": "0" * 64})


def test_real_export_reconstructs_local_and_wide_scores():
    root = Path(__file__).resolve().parents[2] / "docs/explainer/concept-lab/data"
    row = json.loads((root / "measured-sources/exp091-376-result.json").read_text())
    bundle = json.loads((root / "measured.json").read_text())
    for name, p in row["phases"].items():
        inherited = None if name == "prefix" else row["phases"]["prefix"]["best"]["loss"]
        assert curve(p, inherited) == bundle["replay"]["phases"][name]["curve"]
    assert bundle["replay"]["projection"]["dimensions"] == 192
    assert len(bundle["replay"]["topology_graph"]["nodes"]) == 21


def test_public_recipe_archive_respects_four_hour_cutoff():
    p = phase()
    del p["best"]
    p["trace"][1]["seconds"] = 14401
    rows = curve(p, cutoff=14400)
    assert rows[-1]["archive"] == 3.0 and rows[-1]["evaluations"] == 4
