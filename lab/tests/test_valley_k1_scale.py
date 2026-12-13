"""K1 boundary-first starts at a chosen lane count (lab.valley_next.k1.scale_cells)."""
import json

import numpy as np
import pytest

from lab.valley.starts import file_starts
from lab.valley_next.gpt.launch import INSET
from lab.valley_next.k1 import make_cells, scale_cells
from lab.tests.test_valley_k1 import run_dir


def test_scaled_learned_cell_follows_the_k1_side_law_and_concentration(tmp_path):
    run, result, space = run_dir(tmp_path)
    out = scale_cells.make(run, "high-learned", 3000, tmp_path / "s")
    x = np.array(json.loads(open(out["file"]).read())["designs"])
    assert x.shape == (3000, len(space.keys))
    file_starts(out["file"], 77, (space.lo, space.hi), 3000, space.keys)
    f = space.fractions(x)
    k1 = space.fractions(make_cells.build(result, make_cells.load_cut(run)[1], 9)[2]["high", "learned"])
    # the K1 learned cell's per-coordinate upper share is the law; 3,000 draws match it within sampling error
    np.testing.assert_allclose((f > .5).mean(axis=0), (k1 > .5).mean(axis=0), atol=.04)
    near = np.minimum(f, 1 - f) < 2 * INSET
    assert abs(near.mean() - .8) < .02


def test_coin_cell_ignores_the_rejects_and_zero_cell_holds_no_face(tmp_path):
    run, _, space = run_dir(tmp_path)
    coin = np.array(json.loads(open(scale_cells.make(run, "high-coin", 3000, tmp_path / "c")["file"]).read())["designs"])
    assert abs((space.fractions(coin) > .5).mean() - .5) < .02
    zero = np.array(json.loads(open(scale_cells.make(run, "zero-learned", 500, tmp_path / "z")["file"]).read())["designs"])
    f = space.fractions(zero)
    assert np.minimum(f, 1 - f).min() > .009


def test_deterministic_named_by_lanes_and_unknown_cells_refused(tmp_path):
    run, _, _ = run_dir(tmp_path)
    a = scale_cells.make(run, "high-learned", 768, tmp_path / "a")
    b = scale_cells.make(run, "high-learned", 768, tmp_path / "b")
    assert a["sha256"] == b["sha256"] and a["start_file"] == "k1-high-learned-n768"
    assert a["file"].endswith("k1-high-learned-n768/t77.json")
    with pytest.raises(ValueError):
        scale_cells.make(run, "observed-learned", 768, tmp_path / "x")


def test_side_law_equals_the_k1_learned_cell_column_shares_exactly(tmp_path):
    run, result, space = run_dir(tmp_path)
    cut = make_cells.load_cut(run)[1]
    k1 = space.fractions(make_cells.build(result, cut, 9)[2]["high", "learned"])
    points = np.array([lane["final_bounded"] for lane in cut])
    s = ~space.angular
    law = scale_cells.side_law(points[:, s], space.lo[s], space.hi[s], space.logs[s], 9)
    np.testing.assert_array_equal(law, (k1 > .5).mean(axis=0))
