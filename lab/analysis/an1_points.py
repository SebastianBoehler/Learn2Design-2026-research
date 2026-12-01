"""AN1: collect the designs we map — recorded search trajectories plus every atlas endpoint on the same topologies.

Per recorded run (recorder on): the best-so-far design at fixed checkpoints (reservoir best_x / best_t), S2fTX's
live rows at the commit (first chains snapshot) and the budget endpoint. Per topology: every atlas endpoint on the
competition objective (any campaign/method) as context. Writes one jsonl row per design:
{label, case, topology_seed, kind (endpoint|traj|commit), arm, run, t, loss, x}.

    .venv/bin/python -m lab.analysis.an1_points OUT.jsonl ARM=BATCH [ARM=BATCH ...]
e.g. base-leo=b038-i000-r4-leo b10x=b039-i035-r4-leo split=b052-i042-r4-fer base-fer=b053-i000-r4-fer
"""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

from lab.agentkit import design as D
from lab.agentkit import paths as P

CHECKS = (300, 600, 900, 1800, 2700, 3600, 5400, 7200, 10800, 14400)
ATLAS = P.DATA / "atlas" / "atlas.sqlite"


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * np.asarray(z, float)))


def best_at(best_t, best_loss, t):
    """Index of the best-so-far record at time t (records are in time order), or None before the first."""
    i = np.searchsorted(np.asarray(best_t), t, side="right") - 1
    return None if i < 0 else int(i)


def recorded(arm, batch, checks=CHECKS):
    out = []
    d = P.RAW / batch
    for k in sorted(x.name for x in d.iterdir() if x.is_dir() and "." not in x.name):
        rp, rec = d / k / "result.json", d / f"{k}.rec"
        if not (rp.exists() and (rec / "reservoir.npz").exists()):
            continue
        r = json.loads(rp.read_text())
        if r.get("status") != "success" or not r.get("best_bounded"):
            continue
        seed, case, run = int(r["topology_seed"]), k.rsplit("-s", 1)[0], f"{batch}/{k}"
        base = dict(case=case, topology_seed=seed, arm=arm, run=run)
        res = np.load(rec / "reservoir.npz")
        bt, bl, bx = res["best_t"], res["best_loss"], res["best_x"]
        for t in checks:
            if t > float(r["budget"]):
                continue
            i = best_at(bt, bl, t)
            if i is None:
                continue
            out.append(dict(base, label=f"{run}/t{t}", kind="traj", t=float(t), t_rec=float(bt[i]),
                            loss=float(bl[i]), x=[float(v) for v in bx[i]]))
        cp = rec / "chains.npz"
        if cp.exists():
            c = np.load(cp)
            lb, ub = D.bounds(seed)
            live = np.flatnonzero(np.asarray(c["live"][0], bool))
            X = lb + (ub - lb) * sigmoid(np.asarray(c["z"][0], float)[live])
            for j, x in zip(live, X):
                out.append(dict(base, label=f"{run}/commit{j}", kind="commit", t=float(c["t"][0]),
                                loss=float(c["merit"][0][j]), x=[float(v) for v in x]))
        out.append(dict(base, label=f"{run}/final", kind="final", t=float(r["budget"]), loss=float(r["best"]),
                        x=[float(v) for v in r["best_bounded"]]))
    return out


def atlas_endpoints(seeds, exclude_runs=()):
    con = sqlite3.connect(ATLAS)
    q = ("select run, topology_seed, \"case\", campaign, budget, best, x from runs where objective='standard' "
         f"and x is not null and topology_seed in ({','.join('?' * len(seeds))})")
    out = []
    for run, seed, case, camp, budget, best, x in con.execute(q, list(seeds)):
        if any(e in run for e in exclude_runs) or best is None:
            continue
        out.append(dict(label=f"atlas/{run}", case=case, topology_seed=int(seed), kind="endpoint", arm=camp,
                        run=run, t=float(budget), loss=float(best), x=json.loads(x)))
    return out


def main(out, specs):
    pts = []
    for s in specs:
        arm, batch = s.split("=")
        pts += recorded(arm, batch)
    seeds = sorted({p["topology_seed"] for p in pts})
    batches = [s.split("=")[1] for s in specs]
    pts += atlas_endpoints(seeds, exclude_runs=batches)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("".join(json.dumps(p) + "\n" for p in pts))
    kinds = {}
    for p in pts:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    print(json.dumps(dict(points=len(pts), topologies=len(seeds), kinds=kinds)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
