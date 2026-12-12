"""Look for a geometric funnel through feasible endpoints, using a separate run's best as an anchor."""
import ast
import json

import numpy as np
from scipy.stats import rankdata, spearmanr
from scipy.spatial.distance import pdist, squareform

from lab.valley.chart import Chart
from lab.valley_next.gpt.faces import BOUNDS
from lab.valley_next.gpt.passages import OUT, RAW, PANELS, panel_paths

LIMITS = {**BOUNDS, "angle": (-360., 360.), "tuning": (-360., 360.)}


def metrics(x, loss, same, comparison):
    d = squareform(pdist(x, "euclidean"))
    n = len(loss)
    # Subtract each endpoint's mean squared distance to all the other reference finalists.
    # This cancels its squared norm. The residual measures orientation toward the winner.
    residual = d[:n, -1]**2 - (d[:n, n:-1]**2).mean(axis=1, where=comparison)
    winner = np.argmin(loss)
    mask = np.arange(len(loss)) != winner
    other = np.arange(len(loss)) != same
    pair = np.triu_indices(len(loss), 1)
    rank = rankdata(loss)
    mean_rank = (rank[:, None] + rank[None, :])[pair] / 2
    return dict(own=float(spearmanr(loss[mask], d[winner, :n][mask]).statistic),
                external=float(spearmanr(loss[other], d[-1, :n][other]).statistic),
                centered=float(spearmanr(loss[other], residual[other]).statistic),
                pairs=float(spearmanr(mean_rank, d[pair]).statistic))


def analyse(path, anchor):
    run, ref = (json.loads(p.read_bytes()) for p in (path, anchor))
    for k in ("topology", "topology_seed", "optimizer_seed", "optimization_keys"):
        assert run[k] == ref[k]
    assert run["status"] == ref["status"] == "success"
    lanes = [r for r in run["lanes"] if r["queries"] >= 16000 and r["best_loss"] is not None]
    loss = np.array([r["best_loss"] for r in lanes])
    assert len(lanes) >= 5 and loss.min() == run["best"]
    controls = [r for r in ref["lanes"] if r["queries"] >= 4000
                and r["best_loss"] is not None and r["best_loss"] != ref["best"]]
    comparison = np.array([[not run["donors"] or a["lane"] != b["lane"] for b in controls] for a in lanes])
    refs = [r["best_bounded"] for r in controls]
    assert refs
    coordinates = np.vstack([r["best_bounded"] for r in lanes] + refs + [ref["best_bounded"]])
    winner, = [r["lane"] for r in ref["lanes"] if r["best_loss"] == ref["best"]]
    same = -1
    if run["donors"]:
        assert run["donors"] == ref["donors"]
        same = next((i for i, row in enumerate(lanes) if row["lane"] == winner), -1)

    keys = run["optimization_keys"]
    pairs = [tuple(ast.literal_eval(s) for s in k.split("|")) for k in keys]
    props = ["length" if key.startswith("[") else key.split("|")[-1].strip("'") for key in keys]
    limits = np.array([LIMITS[p] for p in props]).T
    chart = Chart(pairs, limits, run["config"]["beamsplitter_gamma"])
    u = (coordinates - chart.low) / chart.width
    idx = chart.logs
    u[:, idx] = np.log(coordinates[:, idx] / chart.low[idx]) / chart.log_width
    box = u[:, [p in BOUNDS for p in props]]
    return dict(path=str(path), anchor=str(anchor), n=len(lanes), same_excluded=same >= 0,
                sources=[run["sources_sha256"], ref["sources_sha256"]], topology=run["topology"],
                chart=metrics(chart.inverse(coordinates), loss, same, comparison), box=metrics(box, loss, same, comparison))


if __name__ == "__main__":
    pairs = [p for panel in PANELS for p in panel_paths(panel)]
    panels = {"uniform": list(zip(pairs[::2], pairs[1::2], strict=True)),
              "donor": [(p, RAW / "b163-i075-r4-fer" / p.parent.name / p.name)
                        for p in sorted(RAW.glob("b165-i075-r4-fer/r4-c*/result.json"))]}
    OUT.mkdir(exist_ok=True, parents=True)
    data = {}
    for panel, paths in panels.items():
        rows = [analyse(p, a) for p, a in paths]
        data[panel] = rows
        print(panel, [r["n"] for r in rows])
        for space in ("chart", "box"):
            for name in ("own", "external", "pairs", "centered"):
                v = np.array([r[space][name] for r in rows])
                print(space, name, v.round(3), v.mean(), v.std(ddof=1)/np.sqrt(len(v)))
    (OUT / "funnel.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
