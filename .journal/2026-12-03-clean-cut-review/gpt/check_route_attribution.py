"""Cross-check time-aligned AN1 routes and losses versus terminal-route attribution."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
from statistics import median, mean

DATA = Path(".journal/day-review-20261011/fused2/data")
AN1 = DATA / "an1-20261201"
RAW = DATA / "lab" / "raw"
ARMS = ("base-leo", "base-fer", "split", "b10x")
MATCHED = {"base-fer/split", "base-leo/b10x"}


def route(p):
    digest = hashlib.sha256(json.dumps(p["x"]).encode()).hexdigest()[:16]
    fname = f'{p["topology_seed"]}-{digest}.json'
    for path in (DATA / "lab" / "diag" / fname, AN1 / "share-cache" / fname):
        if path.exists():
            d = dict(json.loads(path.read_bytes())["hard_MW"])
            n = sum(d.values())
            assert n > 0
            return {k: v/n for k, v in d.items()}
    raise FileNotFoundError(fname)


def overlap(a, b):
    return sum(min(v, b.get(k, 0.)) for k, v in a.items())


def load():
    paths = {}
    manifest = Counter()
    for line in (AN1 / "points-r4.jsonl").read_text().splitlines():
        p = json.loads(line)
        if p["kind"] not in ("traj", "final") or p["arm"] not in ARMS:
            continue
        p["shares"] = route(p)
        key = (p["arm"], p["case"])
        if key not in paths:
            raw = json.loads((RAW / p["run"] / "result.json").read_bytes())
            assert raw["topology_seed"] == p["topology_seed"]
            paths[key] = {"raw": raw, "points": {}}
        entry = paths[key]
        age = int(p["t"]) if p["kind"] == "traj" else "final"
        curve = min((v for t, v in entry["raw"]["curve"] if v is not None and t <= p["t"]), default=None)
        p["curve_loss"] = curve
        if p["kind"] == "traj" and curve is not None:
            manifest["traj_with_raw_curve"] += 1
            if abs(curve-p["loss"]) < 1e-8:
                manifest["traj_matches_curve_to_1e-8"] += 1
        entry["points"][age] = p
    assert len(paths) == 40
    return paths, manifest


def run():
    data, manifest = load()
    out = {}
    for a0, a1 in combinations(ARMS, 2):
        label = f"{a0}/{a1}"
        out[label] = {"matched_cluster": label in MATCHED}
        for t in (3600, 5400, 7200, 10800, 14400):
            rows = []
            for j in range(1,11):
                case = f"r4-c{j}"
                ap, bp = [data[arm, case]["points"] for arm in (a0,a1)]
                av, bv = ap[t], bp[t]
                assert av["topology_seed"] == bv["topology_seed"]
                rows.append(dict(case=case, loss_diff=bv["curve_loss"]-av["curve_loss"],
                                 observed_pair_overlap=overlap(av["shares"],bv["shares"]),
                                 final_pair_overlap=overlap(ap["final"]["shares"],bp["final"]["shares"]),
                                 within_run_overlap=[overlap(p[t]["shares"],p["final"]["shares"]) for p in (ap,bp)],
                                 time_before_checkpoint=[t-p["t_rec"] for p in (av,bv)],
                                 losses_match_curve=[abs(p["loss"]-p["curve_loss"]) < 1e-8 for p in (av,bv)]))
            stats = {}
            for cut in (0.4,0.5,0.6):
                a = [r["observed_pair_overlap"] >= cut for r in rows]
                b = [r["final_pair_overlap"] >= cut for r in rows]
                deltas = [r["loss_diff"] for r in rows]
                stats[cut] = {"same_time": sum(a), "same_final": sum(b), "label_switches": sum(i != j for i,j in zip(a,b)),
                              "same_time_share_contribution": mean(d*s for d,s in zip(deltas,a)),
                              "final_share_contribution": mean(d*s for d,s in zip(deltas,b))}
            out[label][t] = {"mean_loss_diff":mean(r["loss_diff"] for r in rows),
                             "median_time_alignment_lag":median(x for r in rows for x in r["time_before_checkpoint"]),
                             "stats":stats, "rows":rows}
    return {"data_alignment":manifest, "contrasts":out}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
