"""tools/gravitune_bands*.py: per-band ranking, single-band filter and the deeper-than-GraviTune verdict."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))

import gravitune_bands as gb  # noqa: E402
import gravitune_bands_report as rep  # noqa: E402

IDX = dict(
    files={"a.h5": dict(ranges=["supernova"]), "b.h5": dict(ranges=["supernova", "narrow_post_merger"])},
    runs=[dict(file="a.h5", run="0", ranges=["supernova"], band_loss={"supernova": -0.2}, loss=-0.2),
          dict(file="b.h5", run="0", ranges=["narrow_post_merger", "supernova"],
               band_loss={"supernova": -0.7, "narrow_post_merger": 0.1}, loss=-0.3),
          dict(file="a.h5", run="1", ranges=["supernova"], band_loss={"supernova": float("nan")}, loss=None)])


def test_band_runs_ranks_by_per_band_loss_and_filters_single():
    allr = gb.band_runs(IDX, "supernova")
    assert [(r["file"], r["band_stored"]) for r in allr] == [("b.h5", -0.7), ("a.h5", -0.2)]
    assert [r["file"] for r in gb.band_runs(IDX, "supernova", single=True)] == ["a.h5"]
    assert gb.band_runs(IDX, "narrow_post_merger", single=True) == []


def _row(kind, stored, rescored, feasible=True, vac=None, single=True):
    return dict(kind=kind, stored=stored, rescored=rescored, feasible=feasible, vac=vac,
                vac_feasible=vac is not None, single=single)


def test_verdict_uses_vacuum_value_not_stock_for_simplified():
    rows = [_row("full", -0.70, -0.70), _row("simplified", -1.2, -1.2, vac=0.6)]
    s = rep._band_summary("supernova", IDX, rows, dict(best=-0.9, median=-0.8))
    assert s["gravitune_best"] == -0.70  # stock -1.2 is the open-circulator-port artefact
    assert s["ours_deeper"] == dict(best=True, median=True)
    s = rep._band_summary("supernova", IDX, rows, dict(best=-0.75, median=-0.6))
    assert s["ours_deeper"] == dict(best=True, median=False)


def test_infeasible_full_rows_do_not_count():
    rows = [_row("full", -0.9, -0.9, feasible=False), _row("full", -0.5, -0.5)]
    s = rep._band_summary("supernova", IDX, rows, None)
    assert s["gravitune_best"] == -0.5 and s["full"]["n_infeasible"] == 1 and s["ours_deeper"] is None


def test_vacuum_patch_shares_the_linking_registry():
    import gravitune_vacuum as gv
    gv.enable()
    try:
        patched = sys.modules["differometor.simulate"].build
        assert patched is not gv._ORIG
        assert patched.__globals__["LINKING_FUNCTIONS"] is sys.modules["differometor.build"].LINKING_FUNCTIONS
    finally:
        gv.disable()
    assert sys.modules["differometor.simulate"].build is gv._ORIG
