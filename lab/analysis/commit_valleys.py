"""Offline decision check for basin-diverse selection: at S2fTX's commit (0.40), do the committed rows span distinct
power-route valleys, and is the run's final valley, and the deepest valley known for the case, among them?

Uses recorded runs only (recorder on): chains.npz holds S2fTX's rows from the first fused dispatch after the commit
(the 4 committed lineages) to the end. The 16 hand-over rows before the commit are NOT recorded anywhere (result.json
keeps only their merits), so the check is made at the commit, one step after the hand-over.
Valley = `lab basins` share criterion: overlap of hard-side carrier-power shares >= 0.5 (ST1 diagnostics, cached).

    .venv/bin/python -m lab.analysis.commit_valleys OUT.json BATCH [BATCH ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

from lab.agentkit import basins as BS
from lab.agentkit import design as D
from lab.agentkit import paths as P


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * np.asarray(z, float)))


def runs(batches):
    """[(batch, key, case, seed, result, chains)] for recorded runs with a result and a chains snapshot."""
    out = []
    for b in batches:
        d = P.RAW / b
        for k in sorted(x.name for x in d.iterdir() if x.is_dir() and "." not in x.name):
            rp, cp = d / k / "result.json", d / f"{k}.rec" / "chains.npz"
            if rp.exists() and cp.exists():
                r = json.loads(rp.read_text())
                if r.get("status") == "success" and r.get("best_bounded"):
                    out.append((b, k, k.rsplit("-s", 1)[0], int(r["topology_seed"]), r, dict(np.load(cp))))
    return out


def same(a, b):
    o = BS.overlap(a, b) if a and b else None
    return None if o is None else bool(o >= BS.SHARE_CUT)


def clusters(diags):
    """Greedy valley count: a diag joins the first earlier representative it shares a valley with."""
    reps = []
    for g in diags:
        if g is None:
            continue
        if not any(same(g, r) for r in reps):
            reps.append(g)
    return len(reps)


def main(out, batches):
    rs = runs(batches)
    eps, meta = [], []
    for b, k, case, seed, r, c in rs:
        lb, ub = D.bounds(seed)
        live = np.asarray(c["live"][0], bool)
        rows = np.flatnonzero(live)
        X = lb + (ub - lb) * sigmoid(np.asarray(c["z"][0], float)[rows])
        merits = np.asarray(c["merit"][0], float)[rows]
        zl = np.asarray(c["z"][-1], float)
        fin = int(np.nanargmin(np.where(np.asarray(c["live"][-1], bool), c["merit"][-1], np.inf)))
        check = float(np.max(np.abs(lb + (ub - lb) * sigmoid(zl[fin]) - np.asarray(r["best_bounded"]))
                            / np.maximum(ub - lb, 1e-300)))
        m = dict(batch=b, key=k, case=case, seed=seed, best=r.get("best"), commit_t=float(c["t"][0]),
                 commit_merits=merits.tolist(), final_row=fin, map_check=check, labels=[])
        for i, x in enumerate(X):
            lab = f"{b}/{k}/commit{i}"
            eps.append(dict(label=lab, case=case, topology_seed=seed, x=[float(v) for v in x])); m["labels"].append(lab)
        lab = f"{b}/{k}/final"
        eps.append(dict(label=lab, case=case, topology_seed=seed, x=[float(v) for v in r["best_bounded"]]))
        m["final_label"] = lab
        meta.append(m)
    D.power(eps)  # fills the diag cache (ST1 on CPU, ~10 s per new design)
    diag = {e["label"]: BS._diag(e) for e in eps}
    deepest = {}
    for m in meta:
        if m["best"] is not None and (m["case"] not in deepest or m["best"] < deepest[m["case"]]["best"]):
            deepest[m["case"]] = m
    rows = []
    for m in meta:
        cd = [diag[l] for l in m["labels"]]
        fd, dd = diag[m["final_label"]], diag[deepest[m["case"]]["final_label"]]
        lead = int(np.argmin(m["commit_merits"]))
        rows.append(dict(batch=m["batch"], key=m["key"], best=m["best"], map_check=m["map_check"],
                         n_committed=len(cd), n_valleys=clusters(cd),
                         final_in_committed=any(same(g, fd) for g in cd),
                         final_is_leader_valley=same(cd[lead], fd),
                         deepest_best=deepest[m["case"]]["best"], is_deepest_run=deepest[m["case"]] is m,
                         deepest_in_committed=any(same(g, dd) for g in cd),
                         gap_to_deepest=None if m["best"] is None else m["best"] - deepest[m["case"]]["best"]))
    s = lambda f: sum(1 for r in rows if r[f])  # noqa: E731
    summary = dict(runs=len(rows), batches=batches, mean_valleys_at_commit=float(np.mean([r["n_valleys"] for r in rows])),
                   final_in_committed=s("final_in_committed"), final_is_leader_valley=s("final_is_leader_valley"),
                   deepest_in_committed=s("deepest_in_committed"),
                   deepest_in_committed_not_reached=sum(1 for r in rows if r["deepest_in_committed"] and not
                                                        same_valley_final_deepest(r, rows, diag, meta)),
                   max_map_check=max(r["map_check"] for r in rows))
    Path(out).write_text(json.dumps(dict(summary=summary, rows=rows), indent=1))
    print(json.dumps(summary, indent=1))


def same_valley_final_deepest(r, rows, diag, meta):
    m = next(x for x in meta if x["batch"] == r["batch"] and x["key"] == r["key"])
    d = next(x for x in meta if x["case"] == m["case"] and x["best"] == r["deepest_best"])
    return bool(same(diag[m["final_label"]], diag[d["final_label"]]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
