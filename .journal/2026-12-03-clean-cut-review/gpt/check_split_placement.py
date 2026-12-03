"""Recompute retrospective split placement at three clock origins."""
from collections import defaultdict
import json
import re
from statistics import mean
import numpy as np

from check_archive import DATA, load_csv

SPLIT = ["b052-i042-r4-fer", "b073-i042-r4-fer"]


def split_curves():
    data = {}
    seeds = {c["optimizer_seed"]: c["topology_seed"] for c in load_csv("seeds.csv")}
    for label in SPLIT:
        root = DATA / "lab" / "raw" / label
        runs = {}
        for file in sorted(root.glob("*/result.json")):
            r = json.loads(file.read_bytes())
            assert r["status"] == "success"
            assert str(r["topology_seed"]) == seeds[str(r["optimizer_seed"])]
            text = (root / f"{file.parent.name}.err").read_text()
            t = float(re.search(r"warmup done:.*? compiled in ([0-9.]+)s", text)[1])
            gap = r["wall_seconds"] - r["objective_seconds_at_return"]
            runs[file.parent.name] = (r["curve"], t, gap)
        assert len(runs) == 10
        data[label] = runs
    return data


def comparisons():
    official = defaultdict(lambda: defaultdict(list))
    for row in load_csv("checkpoints.csv"):
        if row["best_feasible_loss"]:
            official[int(row["elapsed_minutes"])][row["participant_id"]].append(float(row["best_feasible_loss"]))
    leaderboard = {r["participant_id"]: float(r["mean_feasible_loss"]) for r in load_csv("leaderboard.csv")}
    out = {}
    for batch, rows in split_curves().items():
        out[batch] = {"compile_s": [row[1] for row in rows.values()],
                      "end_wall_minus_objective_s": [row[2] for row in rows.values()]}
        for minute in [15, 30, 60, 120, 180, 240]:
            published = leaderboard if minute == 240 else {
                p: mean(v) for p, v in official[minute].items() if len(v) == 10
            }
            d = {"official_top_six": sorted(published.items(), key=lambda p: p[1])[:6]}
            for origin, which in {"objective": 0, "mandatory_compile_only": 1,
                                  "charge_all_end_clock_gap": 2}.items():
                vals = []
                for key, row in rows.items():
                    offset = row[which] if which else 0
                    loss = min((v for t, v in row[0] if t + offset <= 60*minute and v is not None), default=None)
                    vals.append((key, loss))
                valid = [v for k, v in vals if v is not None]
                value = mean(valid) if valid else None
                d[origin] = dict(n=len(valid), mean=value, values=vals,
                                 position=1+sum(v < value for v in published.values()) if len(valid)==10 else None)
            out[batch][minute] = d
    return out


def paired_repeat():
    batch_names = ["b053-i000-r4-fer","b074-i000-r4-fer",*SPLIT]
    archive = DATA/"lab"
    records = {b:{} for b in batch_names}
    for line in (archive/"runs.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["batch"] in records:
            data = json.loads((archive/"raw"/r["batch"]/r["key"]/"result.json").read_bytes())
            assert data["status"]=="success"
            records[r["batch"]][r["key"]] = (r,data)
    xa,xb,ya,yb = [records[b] for b in batch_names]
    assert xa.keys()==xb.keys()==ya.keys()==yb.keys() and len(xa)==10
    for k in xa:
        for i,j in [(xa[k],xb[k]),(ya[k],yb[k])]:
            assert i[0]["inner_method_sha256"]==j[0]["inner_method_sha256"]
            for name in ("package_sha256","topology_seed","optimizer_seed","cluster","budget"):
                assert i[1][name]==j[1][name]
    rng = np.random.default_rng(20261203)
    out = {}
    for t in (3600,7200,14400):
        x0,x1,y0,y1 = (np.array([min(v for s,v in arm[k][1]["curve"] if s<=t and v is not None)
                                    for k in sorted(xa)]) for arm in [xa,xb,ya,yb])
        values = {"base_repeat":x1-x0,"split_repeat":y1-y0,
                  "split_vs_base_first":y0-x0,"split_vs_base_repeat":y1-x1,
                  "split_vs_base_two_draw_average":.5*(y0+y1-x0-x1)}
        out[t] = {}
        for label,d in values.items():
            out[t][label] = dict(mean=float(np.mean(d)),sd=float(np.std(d,ddof=1)),
                                 max_abs=float(np.max(np.abs(d))),deeper=int(np.sum(d<0)),
                                 ci95=np.quantile(rng.choice(d,size=(10000,len(d))).mean(1),[.025,.975]).tolist(),
                                 delta=d.tolist())
    return out


if __name__ == "__main__":
    print(json.dumps({"placement":comparisons(),"paired_repeat":paired_repeat()}, indent=2))
