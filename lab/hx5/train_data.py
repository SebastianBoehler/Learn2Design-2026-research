"""HX5 offline training data for learned priors (owner update, November 29): what a candidate's prepare(train) sees.

Entries: every lib-v5 design plus the best feasible design of each post-November run (DL1's reader
lab/dl1/harvest.py `read_run` over GM1's source list: DL1's sources plus HX4 and FL1), each with its three quarter turns
(fused2/symmetry.py), loss <= MAX_LOSS, duplicates kept once. Excluded by C4 orbit: every Round 4 case, fresh set 4
(the HX5 holdout) and every HX5 development topology (screen and confirm sets), so no scored target or its rotation is
ever in the training data.

    .venv/bin/python lab/hx5/train_data.py     # writes data/hx5-20261129/train-hx5.json.gz and its manifest
"""
import glob
import gzip
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data"
OUT = DATA / "hx5-20261129/train-hx5.json.gz"
sys.path.insert(0, str(ROOT / "lab/dl1"))
sys.path.insert(0, str(F2))
import harvest as H  # noqa: E402
from symmetry import augment  # noqa: E402

LIB = DATA / "assets/lib-v5.json"
SOURCES = H.SOURCES + ("hx4-20261128", "fl1-20261128")
MAX_LOSS = 0.3


def excluded_orbits(case_files):
    out = set(H.r4_orbits())
    for p in case_files:
        for c in json.loads(Path(p).read_text())["cases"]:
            out |= H.orbit(c["topology"] if "topology" in c else H.problem(int(c["topology_seed"])).topology_string)
    return out


def harvest_runs():
    files = sorted({f for s in SOURCES for f in glob.glob(str(DATA / s / "raw*/**/*.json"), recursive=True)})
    runs = []
    for f in files:
        try:
            rr = H.read_run(f)
        except ValueError:
            rr = None
        if rr is not None:
            loss, seed, topo, kv = rr
            runs.append(dict(topology=topo, loss=round(loss, 6), kind="run", source=str(Path(f).relative_to(F2)),
                             kv=kv))
    return runs, len(files)


def build(case_files):
    excl = excluded_orbits(case_files)
    lib = [dict(e, kind="lib") for e in json.loads(LIB.read_text())["entries"]]
    runs, nfiles = harvest_runs()
    runs = [r for r in runs if r["topology"] not in excl and r["loss"] <= MAX_LOSS]
    pairs = lru_cache(None)(lambda t: H.problem(topology=t).optimization_pairs)
    runs = augment(runs, pairs, MAX_LOSS)
    seen, out = set(), []
    for e in lib + runs:
        tag = (e["topology"], round(e["loss"], 6), e.get("rotation", 0) % 4)
        if e["topology"] in excl or e["loss"] > MAX_LOSS or tag in seen:
            continue
        seen.add(tag)
        out.append(dict(topology=e["topology"], loss=float(e["loss"]), kind=e["kind"], rotation=int(e.get("rotation", 0)),
                        kv=e["kv"]))
    return out, dict(files_scanned=nfiles, excluded_topologies=len(excl))


def main():
    import hx5_cases as cases
    entries, info = build(cases.CASE_FILES)
    text = json.dumps(dict(entries=entries), sort_keys=True, separators=(",", ":")).encode()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(OUT, "wb", mtime=0) as fh:
        fh.write(text)
    L = sorted(e["loss"] for e in entries)
    man = dict(excluded=["R4 orbits"] + [str(Path(p).relative_to(F2)) for p in cases.CASE_FILES], sources=list(SOURCES),
               lib_sha256=hashlib.sha256(LIB.read_bytes()).hexdigest(), max_loss=MAX_LOSS,
               sha256_json=hashlib.sha256(text).hexdigest(), entries=len(entries),
               by_kind={k: sum(e["kind"] == k for e in entries) for k in ("lib", "run")},
               topologies=len({e["topology"] for e in entries}), loss_min=L[0], loss_median=L[len(L) // 2], **info)
    (OUT.parent / "train-hx5-manifest.json").write_text(json.dumps(man, indent=1))
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
