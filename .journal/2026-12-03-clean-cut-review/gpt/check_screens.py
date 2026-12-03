"""Recompute paired short-screen values and label noise provenance from raw."""
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

DATA = Path(".journal/day-review-20261011/fused2/data/lab")
RAW = DATA / "raw"
PROTOCOLS = {
    "cavity_pilot": ("b087-i054-screen-leo", ["b088-i000-screen-leo"]),
    "cavity_screen": ("b089-i054-screen-leo", ["b090-i000-screen-leo"]),
    "basin_slot": ("b091-i055-screen-leo", ["b088-i000-screen-leo", "b090-i000-screen-leo"]),
    "unrecorded_null": ("b014-i000-screen-leo", ["b012-i000-screen-leo"]),
}


def load_batch(label):
    output = {}
    for p in (RAW / label).glob("*/result.json"):
        row = json.loads(p.read_bytes())
        key = p.parent.name
        output[key] = row
    return output


def curve_value(row, t):
    if row["status"] != "success":
        return None
    return min((v for s, v in row["curve"] if s <= t and v is not None), default=None)


def boot(x):
    rng = np.random.default_rng(20261128)
    return np.percentile(rng.choice(x, size=(4000, len(x))).mean(axis=1), [2.5, 97.5]).tolist()


def contrasts():
    result = {}
    for name, (candidate, controls) in PROTOCOLS.items():
        b = load_batch(candidate)
        base = {}
        for label in controls:
            r = load_batch(label)
            assert not r.keys() & base.keys()
            base.update(r)
        paired = {}
        for clock in (300, 1200):
            diff = []
            for key, row in sorted(b.items()):
                c = base[key]
                assert (c["topology_seed"], c["optimizer_seed"], c["budget"], c["cluster"]) == (
                    row["topology_seed"], row["optimizer_seed"], row["budget"], row["cluster"])
                vals = (curve_value(row, clock), curve_value(c, clock))
                diff.append([key, *vals, vals[0]-vals[1]])
            d = [x[-1] for x in diff]
            paired[clock] = dict(paired=diff, mean=float(np.mean(d)), sd=float(np.std(d, ddof=1)),
                                 n_deeper=sum(x<0 for x in d), ci=boot(d))
        result[name] = paired
    return result


def durations():
    out = {}
    for label in ("b012-i000-screen-leo", "b014-i000-screen-leo", "b090-i000-screen-leo",
                  "b038-i000-r4-leo", "b053-i000-r4-fer"):
        b = load_batch(label)
        first = [min(s for s, v in row["curve"] if v is not None) for row in b.values()]
        end = [curve_value(row, row["budget"]) for row in b.values()]
        out[label] = dict(n=len(b), first_full_s=[min(first), max(first)],
                          earliest_feasible_end_mean=float(np.mean(end)))
    return out


def base_pairs():
    record_cohorts = defaultdict(set)
    for line in (DATA / "runs.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["idea"] != "i000" or r.get("cluster") != "leonardo" or r["budget"] != 1200 or not r.get("job"):
            continue
        p = RAW / r["batch"] / (r["key"] + ".rec")
        if p.is_dir():
            record_cohorts[r["batch"]].add(r["key"])
    exact = {}
    for k0, v0 in record_cohorts.items():
        for k1, v1 in record_cohorts.items():
            overlap = v0 & v1
            if k0 < k1 and overlap:
                exact[f"{k0} vs {k1}"] = sorted(overlap)
    return {"recorded_cohort_sizes": {k: len(v) for k,v in record_cohorts.items()},
            "any_overlapping_keys": exact}


if __name__ == "__main__":
    print(json.dumps({"paired": contrasts(), "durations": durations(), "null_pair_keys": base_pairs()}, indent=2))
