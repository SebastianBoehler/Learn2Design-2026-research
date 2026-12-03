"""Squeezer-port state of archived 4-h endpoints: boundary-mirror reflectivity and squeeze dB per squeezer cell."""
import json, sys, glob, numpy as np
from dfbench.problems.uifo.uifo_problem import UIFOProblem
cache = {}
rows = []
for p in sys.argv[1:]:
    for f in sorted(glob.glob(p + "/*/result.json")):
        r = json.load(open(f))
        if r.get("status") != "success": continue
        t = int(r["topology_seed"])
        if t not in cache:
            pr = UIFOProblem(size=3, topology_seed=t); cache[t] = ([f"{q[0]}|{q[-1]}" for q in pr.optimization_pairs], pr.boundaries)
        keys, bnd = cache[t]; x = np.asarray(r["best_bounded"], float)
        sq = [c for c, b in bnd.items() if b == "squeezer"]
        Rs = [x[keys.index(f"m{c}|reflectivity")] for c in sq if f"m{c}|reflectivity" in keys]
        dbs = [x[keys.index(f"boundary{c}|db")] for c in sq if f"boundary{c}|db" in keys]
        rows.append((f.split("raw/")[-1].split("/result")[0], r.get("best"), len(sq), np.round(Rs, 4).tolist(), np.round(dbs, 2).tolist()))
        print(*rows[-1], flush=True)
allR = np.array([v for r in rows for v in r[3]])
print("squeezer boundary mirrors:", len(allR), "with R>0.999:", int((allR > 0.999).sum()), "R<0.9:", int((allR < 0.9).sum()))
