"""Audit whether the inferred bias predicts actual donor starts and their first-rung hits."""
import ast
import json
from pathlib import Path

import numpy as np

from lab.valley.starts import make_starts, uniform_starts
from lab.valley_next.gpt.transport import cool
from lab.valley_next.gpt.faces import BOUNDS, discarded, exponential_score, fit, signature
from lab.valley_next.gpt.passages import ROOT, OUT, PANELS


def inherited(d, starts, props, cut, initial):
    """Match the transfer analysis at 4k, comparing actual vs another funded parent at each site."""
    from lab.valley_next.transfer.inherit import faces

    rows = [e for e in d["lanes"] if e["queries"] >= 4000 and e["best_bounded"] is not None]
    ids = [e["lane"] for e in rows]
    targets = np.array([e["best_bounded"] for e in rows])
    out = {}
    for prop in ("mass", "length", "reflectivity"):
        cols = np.array(props) == prop
        a = faces(starts[ids][:, cols], prop)
        b = faces(targets[:, cols], prop)
        matches = ((b[:, None] == a[None, :]) & (b[:, None] != 0)).sum(axis=2)
        n = int(np.count_nonzero(b))
        same = float(matches.trace() / n)
        other = float((matches.sum() - matches.trace()) / (n * (len(rows) - 1)))
        lo, hi = BOUNDS[prop]
        cooled = lo + (hi - lo) * cool((np.array(cut)[:, cols] - lo) / (hi - lo))
        groups = [initial[:, cols], np.array(cut)[:, cols], cooled, starts[:, cols]]
        occupancy = [[float((faces(group, prop) == side).mean()) for side in (-1, 1)] for group in groups]
        out[prop] = dict(same=same, other=other, excess=same-other, occupancy=occupancy)
    return out


def compare(uniform, donor):
    u, d = (json.loads(Path(r["path"]).read_bytes()) for r in (uniform, donor))
    cut, props = discarded(u)
    bounds = {**BOUNDS, "angle": (-360., 360.), "tuning": (-360., 360.)}
    pairs = [tuple(ast.literal_eval(s) for s in k.split("|")) for k in d["optimization_keys"]]
    limits = np.array([bounds[p] for p in props]).T
    assert u["optimization_keys"] == d["optimization_keys"]
    starts, lineage, receipt = make_starts(ROOT / "data/assets/lib-v6.json", d["topology"], pairs,
                                           limits, len(d["lanes"]))
    assert lineage == d["donors"] and receipt["sha256"] == d["library"]["sha256"]
    # Using physical transfer, before inverse + forward on the chart.
    initial, _, receipt = uniform_starts(limits, len(u["lanes"]), u["optimizer_seed"])
    assert receipt == u["library"]
    hit = np.array([n is not None and n <= 500 for _, n, *_ in donor["first"]])
    assert 0 < hit.sum() < len(hit)
    deltas = []
    means = {}
    for prop, (lo, hi) in BOUNDS.items():
        cols = np.array(props) == prop
        x = signature((np.array(cut)[:, cols] - lo) / (hi - lo))
        z = signature((starts[:, cols] - lo) / (hi - lo))
        diff = exponential_score(fit(x), z)[0] - exponential_score((.5, 1., 1.), z)[0]
        deltas.append(diff)
        means[prop] = [float(np.abs(a).mean()) for a in (x, z)]
    score = np.hstack(deltas).mean(axis=1)
    return dict(uniform=uniform["path"], donor=donor["path"], hits=int(hit.sum()), n=len(hit),
                alignment=float(score.mean()), hit_minus_miss=float(score[hit].mean() - score[~hit].mean()),
                mean_log_proximity=means, inheritance=inherited(d, starts, props, cut, initial))


if __name__ == "__main__":
    rows = []
    for panel in PANELS:
        runs = json.loads((OUT / f"{panel}.json").read_bytes())["runs"]
        rows.extend(compare(u, d) for u, d in zip(runs[::2], runs[1::2], strict=True))
    (OUT / "starts.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    for key in ("alignment", "hit_minus_miss"):
        v = np.array([r[key] for r in rows])
        print(key, v, v.mean(), v.std(ddof=1)/np.sqrt(len(v)))
    for prop in BOUNDS:
        v = np.array([r["mean_log_proximity"][prop] for r in rows])
        print(prop, v.mean(axis=0), v.std(axis=0, ddof=1)/np.sqrt(len(v)))

    for prop in ("mass", "length", "reflectivity"):
        v = np.array([[r["inheritance"][prop][k] for k in ("same", "other", "excess")] for r in rows])
        print(prop, v[:2], v.mean(axis=0), v.std(axis=0, ddof=1)/np.sqrt(len(v)))
        freq = np.array([r["inheritance"][prop]["occupancy"] for r in rows])
        print(prop, "lower/upper", freq.mean(axis=0), "total", freq.sum(axis=2).mean(axis=0),
              "SE", freq.sum(axis=2).std(axis=0, ddof=1)/np.sqrt(len(rows)))
