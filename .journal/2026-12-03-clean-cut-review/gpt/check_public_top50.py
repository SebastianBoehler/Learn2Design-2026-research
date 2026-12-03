"""Descriptive public 50-UIFO topology comparisons. No submissions queried."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

import numpy as np
from scipy import stats

from check_archive import load_csv
from check_route_coverage import route_count, topology_to_string, uifo

HERE = Path(__file__).parent
NAMES = ["seament","asuka","wzyfromhust"]


def read(name):
    with (HERE/f"public-top50-{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def endpoints(rows, col):
    vals = np.array([float(r[col]) for r in rows])
    return dict(n=len(vals),mean=float(vals.mean()),sem=float(stats.sem(vals)),
                min=float(vals.min()),max=float(vals.max()))


def assoc(rows, seed=20261203):
    L = np.array([r["loss"] for r in rows])
    out = {}
    for name in ("squeezers","circulators","homodyne","template_has_sq"):
        x = np.array([r[name] for r in rows],dtype=float)
        if name in {"homodyne","template_has_sq"}:
            out[name] = {bool(i): {"n":int((x==i).sum()),"mean":float(L[x==i].mean()),
                                   "best":float(L[x==i].min())} for i in np.unique(x)}
        else:
            rng = np.random.default_rng(seed)
            boots = rng.integers(len(L), size=(4000,len(L)))
            a, b = [stats.rankdata(v[boots],axis=1) for v in (x,L)]
            a -= a.mean(1,keepdims=True)
            b -= b.mean(1,keepdims=True)
            rho = np.sum(a*b,1)/np.sqrt(np.sum(a*a,1)*np.sum(b*b,1))
            out[name] = {"rho":float(stats.spearmanr(x,L).statistic),
                         "ci95":np.quantile(rho,[.025,.975]).tolist()}
    return out


if __name__ == "__main__":
    entries = json.loads((HERE/"public-top50-manifest.json").read_bytes())["files"]
    digests = {e["path"]:e["sha256"] for e in entries}
    for name in ("seeds","runs","checkpoints"):
        assert hashlib.sha256((HERE/f"public-top50-{name}.csv").read_bytes()).hexdigest()==digests[f"{name}.csv"]
    nodes = {}
    official = load_csv("seeds.csv")
    for r in read("seeds"):
        run = int(r["run_number"])
        if run <= 10:
            assert r==official[run-1]
        s = int(r["topology_seed"])
        _,_,c,b = uifo(size=3,random=True,verbose=True,random_seed=s)
        topology = topology_to_string(c,b,3)
        geometries = route_count(topology,allow_revisit=True,allow_shared_cells=True)
        nodes[run] = dict(seed=s,topology=topology,
                          squeezers=sum(kind=="squeezer" for kind in b.values()),
                          circulators=sum(v[0]=="directional_beamsplitter" for v in c.values()),
                          homodyne=any(kind=="balanced_homodyne" for kind in b.values()),
                          template_has_sq=any(r["possible_squeeze_routes"] for r in geometries))
    runs, check = read("runs"), read("checkpoints")
    out = {}
    for name in NAMES:
        pp = sorted((r for r in runs if r["participant_id"]==name),key=lambda r:int(r["run_number"]))
        assoc_rows = [nodes[int(r["run_number"])]|{"loss":float(r["score_loss"])} for r in pp[10:]]
        dd = {"all_50":endpoints(pp,"score_loss"),"extra_40":endpoints(pp[10:],"score_loss"),
              "additional_40_descriptive_topology_associations":assoc(assoc_rows),
              "additional_40_topology_rows":assoc_rows}
        dd["checkpoint_means"] = {m:mean(float(r["best_feasible_loss"]) for r in check if
                                            r["participant_id"]==name and int(r["elapsed_minutes"])==m)
                                   for m in (15,30,60,120)}
        dd["counter_ratios"] = sorted({int(r["evaluation_count"])/int(r["feasibility_observation_count"]) for r in pp})
        out[name] = dd
    print(json.dumps(out,indent=2))
