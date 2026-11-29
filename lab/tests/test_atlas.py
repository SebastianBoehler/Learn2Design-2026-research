"""lab/atlas: ingest, sqlite build and views on a synthetic data root (no simulation)."""
import json

import numpy as np
import pytest

from lab.atlas import ingest, store, views, views2


def _result(root, rel, seed, best, curve, x, rows=None, **kw):
    p = root / rel / "result.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    r = dict(schema="learn2design.ferranti-result.v1", status="success", topology_seed=seed, optimizer_seed=1,
             budget=1200.0, best=best, curve=curve, best_bounded=x, evals_per_second=100.0, eval_count=10,
             phase_log=[f"done: 1 pre-commit, rows {rows or [best, best + 0.1]}"], **kw)
    p.write_text(json.dumps(r))
    return r


@pytest.fixture
def root(tmp_path):
    d = tmp_path / "data"
    xs = [[0.1, 0.1], [0.11, 0.1], [0.9, 0.9], [0.5, 0.2]]
    bests = [-0.6, -0.59, -0.4, -0.3]
    for i, (x, b) in enumerate(zip(xs, bests)):
        _result(d, f"camp/raw/run{i}", 7, b, [[300.0, b + 0.3], [600.0 + i, b + 0.01], [900.0, b]], x)
    _result(d, "copy/raw/run0", 7, bests[0], [[300.0, bests[0] + 0.3], [600.0, bests[0] + 0.01], [900.0, bests[0]]],
            xs[0])  # byte copy of run0 in another folder: counted once
    _result(d, "camp/raw/band", 7, -0.9, [[300.0, -0.9]], [0.2, 0.2], band="supernova")
    (d / "camp/raw/bad/").mkdir(parents=True)
    (d / "camp/raw/bad/result.json").write_text(json.dumps(dict(status="failed")))
    return d


def test_scan_dedupes_labels_and_reads_chains(root):
    s = ingest.scan(root)
    assert len(s["runs"]) == 5 and s["skipped"] == 1
    assert sorted(r["objective"] for r in s["runs"]).count("standard") == 4
    ends = [c for c in s["chains"] if c["kind"] == "row_end"]
    assert len(ends) == 10 and ingest.chain_ends(dict(phase_log=["rows []"])) == []


def _physics(atlas, root):
    """Fake CPU physics: per-frequency loss whose band 0 carries the depth difference."""
    s = ingest.scan(root)
    atlas.mkdir(parents=True, exist_ok=True)
    legs = {0: ["a|b"], 1: ["a|b"], 2: ["c|d"], 3: ["e|f"]}
    with open(atlas / "physics.jsonl", "w") as fh:
        for r in s["runs"]:
            if r["objective"] != "standard":
                continue
            i = int(r["path"][-1])
            lf = np.full(50, r["best"])
            lf[:10] += 2 * (r["best"] + 0.5)
            lf[10:20] -= 2 * (r["best"] + 0.5)
            lf += r["best"] - lf.mean()
            fh.write(json.dumps(dict(kind="design", design=r["design"], topology_seed=7, loss=r["best"],
                                     sensitivity_loss=r["best"], penalty=0.0, feasible=True, lf=lf.tolist(),
                                     diag=dict(n_hard_at_limit=1, legs_gt3MW=1, series3=0, top_legs=legs[i],
                                               top_leg_MW=[3.4], lock_frac=0.5, max_hard_MW=3.4, n_gt_1MW=1))) + "\n")
    (atlas / "topologies.jsonl").write_text(json.dumps(dict(
        kind="topology", topology_seed=7, topology="AEFBBCDHA-LSSDLHSSLLDS", n_params=2, keys=["p0", "p1"],
        frequencies=np.logspace(np.log10(20), np.log10(5000), 50).tolist(), bounds=[[0, 0], [1, 1]])) + "\n")


def test_build_and_views(root, tmp_path):
    atlas = tmp_path / "atlas"
    _physics(atlas, root)
    m = store.build(root, atlas, compute=False)
    assert m["standard_runs"] == 4 and m["designs_with_physics"] == 4
    con = views.connect(atlas)
    b = views.basins(con)
    names = [(r["basin"], r["runs"], round(r["best"], 2)) for r in b["rows"]]
    assert names[0] == ("B0", 2, -0.6) and len(names) == 3  # two designs share route a|b
    (t,) = views.topologies(con)
    assert t["basins"] == 3 and t["top_share"] == 0.5 and t["n_dirbs"] == 3 and t["n_squeezers"] == 5
    bd = views2.bands(con, 5)
    shares = [r["var_share"]["mean"] for r in bd["rows"]]
    assert abs(sum(shares) - 1) < 1e-9  # exact decomposition
    assert bd["rows"][0]["deep_minus_other"]["mean"] < 0  # deep basin is better in the band we built that way
    tm = views2.timing(con)
    own = [r for r in tm if r["delta"] == 0.02][0]
    assert own["runs"] == 4 and own["t_own"]["median"] == 601.5
    ch = views2.chains(con)
    assert ch["runs"] == 4 and abs(ch["within_02"]["mean"] - 0.5) < 1e-9
    assert "Spearman" in views2.text_cross(views2.cross(con, min_runs=1))
    assert store.topo_features("ABEF-LSDH") == dict(n_bs=2, n_dirbs=2, n_lasers=1, n_squeezers=1, n_detectors=1,
                                                    n_homodyne=1)
