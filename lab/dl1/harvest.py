"""DL1 (docs/research/2026-11-28-dl1-protocol.md): build lib-v5 = lib-v4 + harvested post-November endpoints.

No new compute. One design per run (the harness-scored best feasible design), Round 4 orbits excluded, then
fused2/build_library.py's selection (loss <= 0, <= 4 per topology, losses >= 0.01 apart) and fused2/symmetry.py's
three quarter turns, lock_prior 0.1986. lib-v4's entries stay first and unchanged.

    .venv/bin/python lab/dl1/harvest.py      # writes data/assets/lib-v5.json and data/dl1-20261128/lib-v5-manifest.json
"""
import glob, hashlib, json, sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
sys.path.insert(0, str(F2))
from build_library import pair_key, select  # noqa: E402
from symmetry import augment, turn_topology  # noqa: E402

BASE = F2 / "data/assets/lib-v4.json"
OUT = F2 / "data/assets/lib-v5.json"
MANIFEST = F2 / "data/dl1-20261128/lib-v5-manifest.json"
SOURCES = ("hx1-20261126", "hx1r2-20261127", "hx2-20261127", "hx3-20261128", "ct1-20261127", "gs1-20261128")
PRIOR, PER_TOPOLOGY, MIN_GAP, MAX_LOSS = 0.1986, 4, 0.01, 0.0
EVAL_SCHEMAS = ("learn2design.hx1.eval.v1", "learn2design.hx2.eval.v1", "learn2design.hx3.eval.v1")


def r4_seeds():
    return [int(l.split()[1]) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]


@lru_cache(None)
def problem(seed=None, topology=None):
    from dfbench.problems import UIFOProblem
    return UIFOProblem(size=3, topology_seed=seed) if topology is None else UIFOProblem(size=3, topology=topology)


def orbit(t):
    out, cur = {t}, t
    for _ in range(3):
        cur = turn_topology(cur)
        out.add(cur)
    return out


def r4_orbits():
    return set().union(*(orbit(problem(s).topology_string) for s in r4_seeds()))


def read_run(p):
    """(loss, topology_seed, topology, kv) of a run's best feasible design, or None."""
    try:
        r = json.loads(Path(p).read_text())
    except (ValueError, OSError):
        return None
    if not isinstance(r, dict) or r.get("best") is None or r.get("topology_seed") is None:
        return None
    seed, loss = int(r["topology_seed"]), float(r["best"])
    if not np.isfinite(loss):
        return None
    if r.get("schema") in EVAL_SCHEMAS and r.get("best_x") and r.get("keys"):
        keys, x, topo = list(r["keys"]), r["best_x"], r.get("target")
    elif r.get("schema") == "learn2design.ferranti-result.v1" and r.get("status") == "success" and r.get("best_bounded"):
        x, topo, keys = r["best_bounded"], None, None
    else:
        return None
    pkeys = [pair_key(q) for q in problem(seed).optimization_pairs]
    keys = keys or pkeys
    if keys != pkeys or len(x) != len(keys):
        raise ValueError(f"{p}: keys differ from UIFOProblem({seed}).optimization_pairs")
    topo = topo or problem(seed).topology_string
    assert topo == problem(seed).topology_string, p
    return loss, seed, topo, dict(zip(keys, map(float, x)))


def harvest():
    files = sorted({f for s in SOURCES for f in glob.glob(str(F2 / "data" / s / "raw/**/*.json"), recursive=True)})
    excl, runs, dropped_r4, skipped = r4_orbits(), [], 0, 0
    for f in files:
        rr = read_run(f)
        if rr is None:
            skipped += 1
            continue
        if rr[2] in excl:
            dropped_r4 += 1
            continue
        runs.append((rr[0], rr[1], str(Path(f).relative_to(F2)), rr[3], rr[2]))
    return files, runs, dropped_r4, skipped


def main():
    files, runs, dropped_r4, skipped = harvest()
    rows = sorted(((loss, seed, src, kv) for loss, seed, src, kv, _ in runs), key=lambda r: (r[0], r[2]))
    picked = select(rows, MAX_LOSS, PER_TOPOLOGY, MIN_GAP, set())
    new = [dict(topology=problem(seed).topology_string, topology_seed=seed, loss=round(loss, 6), source=src,
                lock_prior=PRIOR, kv=kv) for loss, seed, src, kv in picked]
    pairs = lru_cache(None)(lambda t: problem(topology=t).optimization_pairs)
    new = augment(new, pairs, MAX_LOSS)
    base = json.loads(BASE.read_text())["entries"]
    excl = r4_orbits()
    assert not any(e["topology"] in excl for e in new)
    text = json.dumps(dict(entries=base + new), sort_keys=True, separators=(",", ":"))
    OUT.write_text(text)
    L = np.array([e["loss"] for e in base + new])
    Ln = np.array([e["loss"] for e in new])
    q = lambda a: dict(zip(("min", "p10", "median", "p90", "max"), np.round(np.percentile(a, [0, 10, 50, 90, 100]), 4).tolist()))
    man = dict(protocol="docs/research/2026-11-28-dl1-protocol.md", base=str(BASE.relative_to(F2)),
               base_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest(), out=str(OUT.relative_to(F2)),
               sha256=hashlib.sha256(text.encode()).hexdigest(), sources=SOURCES,
               rule=dict(prior=PRIOR, per_topology=PER_TOPOLOGY, min_gap=MIN_GAP, max_loss=MAX_LOSS, rotations=3),
               files_scanned=len(files), runs_read=len(runs) + dropped_r4, runs_dropped_r4_orbit=dropped_r4,
               files_skipped=skipped, runs_kept=len(runs),
               run_topologies=len({r[4] for r in runs}), runs_at_or_below_0=sum(r[0] <= MAX_LOSS for r in runs),
               selected_designs=len(picked), added_entries=len(new),
               added_topologies=len({e["topology"] for e in new}), base_entries=len(base), total_entries=len(base) + len(new),
               total_topologies=len({e["topology"] for e in base + new}),
               loss_added=q(Ln), loss_total=q(L), loss_base=q([e["loss"] for e in base]),
               below_m06=dict(base=int(sum(e["loss"] < -0.6 for e in base)), added=int((Ln < -0.6).sum()), total=int((L < -0.6).sum())),
               selected=[dict(source=src, topology_seed=seed, loss=round(loss, 6)) for loss, seed, src, _ in picked],
               files=[str(Path(f).relative_to(F2)) for f in files])
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k not in ("selected", "files")}, indent=1))


if __name__ == "__main__":
    main()
