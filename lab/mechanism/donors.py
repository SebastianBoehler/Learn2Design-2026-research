"""Which library donor does each band endpoint resemble, and how much of its structure survived?

S2fTX transplants library entries by (component, property) key onto the target topology, excluding the
target's own orbit, so a band design's seed is an entry from another topology. Without lineage logs we
infer it: the transplanted entry nearest to the endpoint in the optimizer's logit coordinates.
'Structure' = the binary reflectivity pattern (R > 0.5: wall/coupler, else open), compared with the
same agreement against random library entries and against the broadband design of the same topology.

    .venv/bin/python -m lab.mechanism.donors --dirs D/broadband D/t1 --out D/donors.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from lab.mechanism.metrics import load, param_diff

FUSED2 = Path(".journal/day-review-20261011/fused2")
LIBS = {"v1": FUSED2 / "assets/endpoint_library.json", "v1-shuffled": FUSED2 / "assets/lib-v1-shuffled.json"}


def _base():
    sys.path.insert(0, str(FUSED2))
    import s2ft_base as B  # noqa: E402  (frozen research module, read-only use)

    return B


def orbit(B, topo):
    out, t = {topo}, topo
    for _ in range(3):
        t = B.turn_topology(t)
        out.add(t)
    return out


def z_of(x, lb, ub):
    u = np.clip((np.asarray(x) - lb) / (ub - lb), 1e-6, 1 - 1e-6)
    return np.log(u / (1 - u))


def analyse(s, entries, B, bb=None, rng=None):
    lb, ub = (np.asarray(v) for v in s["bounds"])
    keys = s["keys"]
    own = orbit(B, s["topology"])
    lib = [e for e in entries if e["topology"] not in own]
    X = np.array([B.transplant(e["kv"], keys, lb, ub) for e in lib])
    z0 = z_of(s["x"], lb, ub)
    Z = z_of(X, lb, ub)
    dist = np.sqrt(np.mean((Z - z0) ** 2, axis=1))
    j = int(np.argmin(dist))
    refl = np.array([k.endswith("'reflectivity'") or k.endswith("'reflectivity')") for k in keys])
    pat = lambda x: np.asarray(x)[refl] > 0.5
    agree = lambda x: float(np.mean(pat(x) == pat(s["x"])))
    rnd = rng.choice(len(lib), size=min(50, len(lib)), replace=False)
    donor = dict(keys=keys, x=X[j].tolist())
    moved = param_diff(s, donor)
    out = dict(
        id=s["id"],
        arm=s["arm"],
        band=s["band"],
        loss=s["loss"],
        n_library=len(lib),
        nearest=lib[j].get("source", ""),
        nearest_topology=lib[j]["topology"],
        nearest_loss=float(lib[j]["loss"]),
        dist_nearest=float(dist[j]),
        dist_median=float(np.median(dist)),
        refl_agree_nearest=agree(X[j]),
        refl_agree_random=float(np.mean([agree(X[i]) for i in rnd])),
        moved_from_donor={k: float(np.median(v)) if len(v) else None for k, v in moved.items()},
        frac_tuning_moved_from_donor=float(np.mean(moved["tuning_deg"] > 0.01)),
    )
    if bb is not None:
        out["dist_bb_same_topology"] = float(np.sqrt(np.mean((z_of(bb["x"], lb, ub) - z0) ** 2)))
        out["refl_agree_bb"] = agree(bb["x"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dirs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    B = _base()
    summ = load(a.dirs)
    libs = {k: json.loads(p.read_text())["entries"] for k, p in LIBS.items()}
    bb = {s["topology_seed"]: s for s in summ.values() if s["arm"] == "R3"}
    rng = np.random.default_rng(0)
    rows = []
    for s in sorted(summ.values(), key=lambda s: s["id"]):
        if s["arm"] not in ("t1A", "t2A", "t1C", "R3"):
            continue
        lib = libs["v1-shuffled"] if s["arm"] == "t1C" else libs["v1"]
        rows.append(analyse(s, lib, B, bb.get(s["topology_seed"]) if s["arm"] != "R3" else None, rng))
        print(rows[-1]["id"], f"{rows[-1]['dist_nearest']:.2f}", f"{rows[-1]['refl_agree_nearest']:.2f}", flush=True)
    Path(a.out).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
