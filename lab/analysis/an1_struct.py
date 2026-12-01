"""AN1 analysis 4: structural predictors of how deep our runs get on a topology.

Across atlas topologies with >= MIN standard runs: Spearman between each topology count (atlas `topologies`) and
(a) the best endpoint, (b) the median endpoint, (c) the share of runs in the deepest power-route basin, with a 95 %
bootstrap over topologies. On the ten Round 4 cases also against seament's mean official score and our gap to it.

    .venv/bin/python -m lab.analysis.an1_struct OUT.json
"""
import csv
import json
import sqlite3
import sys

import numpy as np

from lab.agentkit import paths as P
from lab.analysis import an1_core as C
from lab.analysis.an1_freq import ATLAS

MIN = 5
FEATS = ("n_dirbs", "n_bs", "n_params", "n_lasers", "n_squeezers", "n_homodyne", "n_detectors")
R4 = P.CAMPAIGN_DATA / "official-round4"


def boot_rho(a, b, n=2000, seed=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    bs = [C.spearman(a[i], b[i]) for i in (rng.integers(0, len(a), len(a)) for _ in range(n)) if np.ptp(a[i]) > 0]
    return C.spearman(a, b), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main(out):
    con = sqlite3.connect(ATLAS)
    tops = {r[0]: dict(zip(["seed", *FEATS], r)) for r in con.execute(
        f"select topology_seed, {', '.join(FEATS)} from topologies")}
    per = {}
    for seed, best in con.execute("select topology_seed, best from runs where objective='standard' and best is not "
                                  "null"):
        per.setdefault(seed, []).append(best)
    deep = {s: (n1 / max(n, 1)) for s, n1, n in con.execute(
        "select topology_seed, sum(case when rank=1 then n_runs else 0 end), sum(n_runs) from basins group by 1")}
    seeds = [s for s, v in per.items() if len(v) >= MIN and s in tops]
    y = dict(best=[min(per[s]) for s in seeds], median=[float(np.median(per[s])) for s in seeds],
             deepest_share=[deep.get(s, np.nan) for s in seeds])
    res = dict(n_topologies=len(seeds), atlas={})
    for f in FEATS:
        x = [tops[s][f] for s in seeds]
        res["atlas"][f] = {k: boot_rho(x, v) for k, v in y.items() if not np.isnan(v).any()}
    runs = list(csv.DictReader(open(R4 / "runs.csv")))
    sd = {int(r["run_number"]): int(r["topology_seed"]) for r in csv.DictReader(open(R4 / "seeds.csv"))}
    sea = {}
    for r in runs:
        if r["participant_id"] == "seament" and r["score_loss"]:
            sea.setdefault(sd[int(r["run_number"])], []).append(float(r["score_loss"]))
    r4 = [s for s in sea if s in per and s in tops]
    ours, theirs = [min(per[s]) for s in r4], [float(np.mean(sea[s])) for s in r4]
    nd = [tops[s]["n_dirbs"] for s in r4]
    res["r4"] = dict(n=len(r4), ours_vs_dirbs=boot_rho(nd, ours), seament_vs_dirbs=boot_rho(nd, theirs),
                     gap_vs_dirbs=boot_rho(nd, np.subtract(ours, theirs)),
                     rows=[dict(seed=s, n_dirbs=a, ours_best=o, seament=t) for s, a, o, t in zip(r4, nd, ours, theirs)])
    open(out, "w").write(json.dumps(res, indent=1))
    for f, v in res["atlas"].items():
        print(f"{f:12s}", "  ".join(f"{k} {m:+.2f} [{lo:+.2f},{hi:+.2f}]" for k, (m, lo, hi) in v.items()))
    print("R4", {k: [round(x, 2) for x in v] for k, v in res["r4"].items() if k.endswith("dirbs")})


if __name__ == "__main__":
    main(sys.argv[1])
