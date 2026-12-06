"""LIB6: build lib-v6 = lib-v5 + the harvest endpoints (Dec 5, 2026; approach review: the donor library is the limit).

Harvest: reskeep256 (lab i066) at native 4 h on the 96 LIB6 topologies (lab/lib6/harvest_cases.py; 48 with at most
three directional beamsplitters), batch b136-i066-harvest-leo. Selection and augmentation exactly as DL1
(lab/dl1/harvest.py): one design per run (best feasible, `best_bounded`), loss <= 0, at most 4 per topology, losses
>= 0.01 apart, three quarter turns, lock_prior 0.1986; lib-v5's entries stay first and unchanged. Round-4 orbits and
fresh-set-4 orbits (the confirm holdout) are excluded.

    .venv/bin/python lab/lib6/build_lib.py [--dry] [--glob 'data/lab/raw/b136-*/*/result.json']
writes data/assets/lib-v6.json and data/lib6-20261205/lib-v6-manifest.json (refuses to overwrite lib-v6).
"""
import argparse, glob, hashlib, json, sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab.dl1 import harvest as DL  # noqa: E402  (problem, orbit, r4_orbits, read_run; puts fused2 on sys.path)
from build_library import select  # noqa: E402
from symmetry import augment  # noqa: E402

F2 = DL.F2
BASE = F2 / "data/assets/lib-v5.json"
OUT = F2 / "data/assets/lib-v6.json"
MANIFEST = F2 / "data/lib6-20261205/lib-v6-manifest.json"
GLOB = "data/lab/raw/b136-i066-harvest-leo/*/result.json"
FRESH4 = F2 / "data/hx4-20261128/fresh4-cases.json"


PROPS = ["reflectivity", "tuning", "db", "angle", "power", "mass", "length"]  # as UIFOProblem.__init__


def fast_topology(seed):
    """UIFOProblem(size=3, topology_seed=seed).topology_string without the reference simulation or build steps."""
    from differometor.setups import uifo
    from dfbench.problems.uifo.uifo_problem import topology_to_string
    _, _, c, b = uifo(size=3, mode="space_modulation", random=True, verbose=True, random_seed=seed)
    return topology_to_string(c, b, 3)


def fast_pairs(topology):
    """UIFOProblem(size=3, topology=t).optimization_pairs, same construction minus the simulation (checked below)."""
    from differometor.setups import uifo, constrain_inter_grid_cell_spaces
    from dfbench.problems.uifo.uifo_problem import topology_from_string
    c, b = topology_from_string(topology, 3)
    _, cpp, _, _ = uifo(size=3, mode="space_modulation", random=True, verbose=True, centers=c, boundaries=b)
    return constrain_inter_grid_cell_spaces(cpp, PROPS)


def excluded():
    f4 = set().union(*(DL.orbit(c["topology"]) for c in json.loads(FRESH4.read_text())["cases"]))
    return DL.r4_orbits() | f4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--glob", default=GLOB)
    a = ap.parse_args()
    files = sorted(glob.glob(str(F2 / a.glob)))
    excl, runs, dropped, skipped = excluded(), [], 0, 0
    for f in files:
        rr = DL.read_run(f)
        if rr is None:
            skipped += 1
            continue
        if rr[2] in excl:
            dropped += 1
            continue
        runs.append((rr, f))
    rows = sorted(((loss, seed, str(Path(f).relative_to(F2)), kv) for (loss, seed, _t, kv), f in runs),
                  key=lambda r: (r[0], r[2]))
    picked = select(rows, DL.MAX_LOSS, DL.PER_TOPOLOGY, DL.MIN_GAP, set())
    new = [dict(topology=fast_topology(seed), topology_seed=seed, loss=round(loss, 6), source=src,
                lock_prior=DL.PRIOR, kv=kv) for loss, seed, src, kv in picked]
    Lr = np.array([r[0][0] for r in runs]) if runs else np.array([np.nan])
    summary = dict(files=len(files), runs_kept=len(runs), dropped_excluded_orbit=dropped, skipped=skipped,
                   selected=len(picked), run_loss_median=float(np.nanmedian(Lr)), run_loss_min=float(np.nanmin(Lr)))
    if a.dry:
        print(json.dumps(summary, indent=1))
        return
    assert not OUT.exists(), "lib-v6 already built"
    pairs = lru_cache(None)(fast_pairs)
    for loss, seed, src, kv in picked[:2]:  # the fast path must equal the full problem object
        P = DL.problem(seed)
        assert P.topology_string == fast_topology(seed) and list(P.optimization_pairs) == list(fast_pairs(P.topology_string))
    new = augment(new, pairs, DL.MAX_LOSS)
    assert not any(e["topology"] in excl for e in new)
    base = json.loads(BASE.read_text())["entries"]
    text = json.dumps(dict(entries=base + new), sort_keys=True, separators=(",", ":"))
    OUT.write_text(text)
    L, Ln = np.array([e["loss"] for e in base + new]), np.array([e["loss"] for e in new])
    q = lambda v: dict(zip(("min", "p10", "median", "p90", "max"), np.round(np.percentile(v, [0, 10, 50, 90, 100]), 4).tolist()))  # noqa: E731
    man = dict(protocol="lab/lib6/build_lib.py (LIB6, Dec 5 2026)", base=str(BASE.relative_to(F2)),
               base_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest(), out=str(OUT.relative_to(F2)),
               sha256=hashlib.sha256(text.encode()).hexdigest(), glob=a.glob, **summary,
               rule=dict(prior=DL.PRIOR, per_topology=DL.PER_TOPOLOGY, min_gap=DL.MIN_GAP, max_loss=DL.MAX_LOSS,
                         rotations=3, excluded="Round-4 and fresh-set-4 orbits"),
               added_entries=len(new), added_topologies=len({e["topology"] for e in new}), base_entries=len(base),
               total_entries=len(base) + len(new), loss_added=q(Ln), loss_total=q(L),
               loss_base=q([e["loss"] for e in base]),
               below_m06=dict(base=int(sum(e["loss"] < -0.6 for e in base)), added=int((Ln < -0.6).sum()),
                              total=int((L < -0.6).sum())),
               picked=[dict(source=src, topology_seed=seed, loss=round(loss, 6)) for loss, seed, src, _ in picked])
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k != "picked"}, indent=1))


if __name__ == "__main__":
    main()
