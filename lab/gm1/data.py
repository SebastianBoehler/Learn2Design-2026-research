"""GM1 training data: every deep feasible design we have, with topology identity, holdouts excluded by C4 orbit.

Sources: lib-v5 (all entries, with their quarter turns) plus the best feasible design of every post-November run in
SOURCES (DL1's reader, lab/dl1/harvest.py `read_run`, here also HX4 and FL1), each with its three quarter turns
(fused2/symmetry.py). Designs with loss above MAX_LOSS are dropped; duplicates (same topology, loss to 1e-6) kept once.
Always excluded: every Round 4 orbit and fresh set 4 (HX4's holdout). `--holdout fresh3` also excludes HX3's fresh set
3, the offline-check targets.

    .venv/bin/python lab/gm1/data.py --holdout fresh3 --out .../data/gm1-20261129/train-xf3.json.gz
    .venv/bin/python lab/gm1/data.py --holdout none   --out .../data/gm1-20261129/train-all.json.gz
"""
import argparse, gzip, hashlib, json, sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data"
sys.path.insert(0, str(ROOT / "lab/dl1"))
sys.path.insert(0, str(ROOT / "lab/gm1"))
import harvest as H  # noqa: E402
import encoding as E  # noqa: E402
from symmetry import augment  # noqa: E402

LIB = DATA / "assets/lib-v5.json"
SOURCES = H.SOURCES + ("hx4-20261128", "fl1-20261128")
MAX_LOSS = 0.3
HOLDOUTS = dict(fresh3=DATA / "hx3-20261128/fresh3-cases.json", fresh4=DATA / "hx4-20261128/fresh4-cases.json")


def case_orbits(path):
    return set().union(*(H.orbit(c["topology"]) for c in json.loads(Path(path).read_text())["cases"]))


def harvest_runs():
    import glob
    files = sorted({f for s in SOURCES for f in glob.glob(str(DATA / s / "raw*/**/*.json"), recursive=True)})
    runs, skipped = [], 0
    for f in files:
        try:
            rr = H.read_run(f)
        except ValueError:
            rr = None
        if rr is None:
            skipped += 1
            continue
        loss, seed, topo, kv = rr
        runs.append(dict(topology=topo, topology_seed=seed, loss=round(loss, 6), kind="run",
                         source=str(Path(f).relative_to(F2)), kv=kv))
    return runs, len(files), skipped


def build(holdout):
    excl = H.r4_orbits() | case_orbits(HOLDOUTS["fresh4"])
    if holdout != "none":
        excl |= case_orbits(HOLDOUTS[holdout])
    lib = [dict(e, kind="lib") for e in json.loads(LIB.read_text())["entries"]]
    runs, nfiles, skipped = harvest_runs()
    runs = [r for r in runs if r["topology"] not in excl and r["loss"] <= MAX_LOSS]
    pairs = lru_cache(None)(lambda t: H.problem(topology=t).optimization_pairs)
    runs = augment(runs, pairs, MAX_LOSS)
    seen, out = set(), []
    for e in lib + runs:
        tag = (e["topology"], round(e["loss"], 6), e.get("rotation", 0) % 4)
        if e["topology"] in excl or e["loss"] > MAX_LOSS or tag in seen:
            continue
        seen.add(tag)
        keys = list(e["kv"])
        E.features(keys, e["topology"])  # every key must have a role
        out.append(dict(topology=e["topology"], loss=float(e["loss"]), kind=e["kind"], source=e.get("source"),
                        rotation=int(e.get("rotation", 0)), kv=e["kv"]))
    return out, dict(files_scanned=nfiles, files_skipped=skipped, runs_kept=len([r for r in runs if "rotation" not in r]),
                     excluded_topologies=len(excl))


def stats(entries):
    L = np.array([e["loss"] for e in entries])
    q = lambda a: np.round(np.percentile(a, [0, 10, 50, 90, 100]), 4).tolist()  # noqa: E731
    orbits = Counter(E.orbit_id(e["topology"]) for e in entries)
    return dict(entries=len(entries), unrotated=sum(e["rotation"] == 0 for e in entries),
                by_kind=dict(Counter(e["kind"] for e in entries)), topologies=len({e["topology"] for e in entries}),
                orbits=len(orbits), per_orbit_q=q(list(orbits.values())), loss_q_min_p10_med_p90_max=q(L),
                below=dict((str(t), int((L < t).sum())) for t in (0.0, -0.4, -0.6, -0.7, -0.8)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", choices=("fresh3", "none"), required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    entries, info = build(a.holdout)
    text = json.dumps(dict(entries=entries), sort_keys=True, separators=(",", ":")).encode()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(a.out, "wb", mtime=0) as fh:
        fh.write(text)
    man = dict(holdout=a.holdout, always_excluded=["R4 orbits", "fresh4 orbits"], sources=list(SOURCES),
               lib=str(LIB.relative_to(F2)), lib_sha256=hashlib.sha256(LIB.read_bytes()).hexdigest(),
               max_loss=MAX_LOSS, sha256_json=hashlib.sha256(text).hexdigest(), **info, **stats(entries))
    Path(a.out.replace(".json.gz", "-manifest.json")).write_text(json.dumps(man, indent=1))
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
