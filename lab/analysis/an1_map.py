"""AN1 analysis 1: maps of recorded designs per topology, valley labels, and how early a run's final valley shows.

Input: a points file from an1_points (diagnostics cached by an1_diag). Per topology:
  * valley labels from the share metric over ALL its designs (endpoints, trajectories, commit rows), deepest first;
  * 2-D maps: PCA on physics features, PCA on unit features, classical MDS on 1 - share overlap;
  * which representation places designs near designs of similar depth (kNN depth Spearman, endpoints only);
  * per recorded run and checkpoint: does the best-so-far design already sit in the run's final valley, and in the
    topology's deepest known valley.
Output JSON (coordinates per design and the summaries) for an1_fig.

    .venv/bin/python -m lab.analysis.an1_map POINTS.jsonl OUT.json
"""
import json
import sys

import numpy as np

from lab.analysis import an1_core as C


def per_topology(pts):
    seed = pts[0]["topology_seed"]
    top = C.topology(seed)
    X = np.array([p["x"] for p in pts], float)
    loss = np.array([p["loss"] for p in pts], float)
    diags = [C.diag(p) for p in pts]
    S, comps = C.share_vectors(diags)
    Dm = C.share_distance(S)
    lab, reps = C.valleys(loss, Dm)
    Fp = C.physics_features(X, top["keys"], top["bounds"])
    Fu = C.unit_features(X, top["bounds"])
    ok = ~np.isnan(np.diag(Dm))
    end = np.array([p["kind"] in ("endpoint", "final") for p in pts])
    xy_p, ev_p = C.pca(Fp, fit_rows=end)
    xy_u, ev_u = C.pca(Fu, fit_rows=end)
    xy_s = np.full((len(pts), 2), np.nan)
    ev_s = [np.nan, np.nan]
    if ok.sum() >= 3:
        xy_s[ok], ev_s = C.mds(Dm[np.ix_(ok, ok)])
    eu = lambda F: np.sqrt(((F[:, None] - F[None]) ** 2).mean(-1))  # noqa: E731
    e = np.flatnonzero(end & ok)
    knn = {}
    if len(e) >= 6:
        knn = dict(physics=C.knn_depth(eu(Fp[e]), loss[e]), unit=C.knn_depth(eu(Fu[e]), loss[e]),
                   share=C.knn_depth(Dm[np.ix_(e, e)], loss[e]))
    vloss = {}
    for v in set(lab[lab >= 0].tolist()):
        vloss[v] = float(loss[lab == v].min())
    rows = []
    for i, p in enumerate(pts):
        rows.append(dict(label=p["label"], kind=p["kind"], arm=p["arm"], run=p["run"], t=p["t"], loss=p["loss"],
                         valley=int(lab[i]), physics=xy_p[i].tolist(), unit=xy_u[i].tolist(),
                         share=xy_s[i].tolist()))
    timeline = []
    for run in sorted({p["run"] for p in pts if p["kind"] == "final"}):
        idx = [i for i, p in enumerate(pts) if p["run"] == run]
        fin = next(i for i in idx if pts[i]["kind"] == "final")
        for i in idx:
            if pts[i]["kind"] == "traj" and lab[i] >= 0 and lab[fin] >= 0:
                timeline.append(dict(run=run, arm=pts[i]["arm"], t=pts[i]["t"], loss=pts[i]["loss"],
                                     in_final=bool(lab[i] == lab[fin]), in_deepest=bool(lab[i] == 0),
                                     final_overlap=float(1 - Dm[i, fin])))
        com = [i for i in idx if pts[i]["kind"] == "commit"]
        timeline.append(dict(run=run, arm=pts[fin]["arm"], t=None, kind="commit",
                             final_in_commit=bool(any(lab[i] == lab[fin] for i in com)),
                             deepest_in_commit=bool(any(lab[i] == 0 for i in com)),
                             final_valley=int(lab[fin]), final_loss=pts[fin]["loss"]))
    return dict(seed=seed, case=next(p["case"] for p in pts if p["kind"] == "final"), n=len(pts), n_diag=int(ok.sum()),
                n_valleys=len(reps), valley_best=vloss, explained=dict(physics=list(map(float, ev_p)),
                unit=list(map(float, ev_u)), share=list(map(float, ev_s))), knn=knn, rows=rows, timeline=timeline)


def main(src, out):
    pts = [json.loads(l) for l in open(src)]
    by = {}
    for p in pts:
        by.setdefault(p["topology_seed"], []).append(p)
    res = [per_topology(v) for v in by.values()]
    open(out, "w").write(json.dumps(res))
    for r in sorted(res, key=lambda r: r["case"]):
        print(r["case"], r["n"], "diag", r["n_diag"], "valleys", r["n_valleys"],
              "knn", {k: round(v, 2) for k, v in r["knn"].items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
