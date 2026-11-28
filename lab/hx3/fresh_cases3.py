"""HX3 holdout: ten fresh UIFO size-3 topologies (fresh set 3), disjoint from the challenge tasks, from HX1's fresh set
(fresh set 1, of which HX2 Step 2 used fx-c1..c5) and from HX2's test set (fresh set 2).

    .venv/bin/python lab/hx3/fresh_cases3.py        # writes data/hx3-20261128/fresh3-cases.json (refuses to redraw)
Rule as lab/hx2/fresh_cases2.py (public generator ``UIFOProblem(size=3, topology_seed=s)``, readout as in the challenge
tasks, not a challenge or difo-public seed, C4 orbit outside every Round 3/4 task and every earlier fresh topology),
plus one exclusion: no design on the topology's orbit in lib-v4 or in HX1's training set (train-v1.json), so neither
the library nor prepare() has seen the target. Optimizer seeds (S2fTX control only) come from a second stream.
"""
import json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/hx3-20261128"
META_SEED, N = 2026112803, 10
DIFO_PUBLIC = {147374465, 751635400, 1092747224, 854759059}
EARLIER = [F2 / "data/hx1-20261126/fresh-cases.json", F2 / "data/hx2-20261127/test-cases.json"]


def readout(topo):
    b = topo.split("-")[1]
    return b.count("D"), b.count("H")


def main():
    sys.path.insert(0, str(F2))
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    import s2ft_base as B
    chal = {}
    for r in ("r3", "r4"):
        for i, l in enumerate((F2 / f"{r}cases.txt").read_text().splitlines(), 1):
            chal[f"{r}-c{i}"] = int(l.split()[1])
    earlier = [c for p in EARLIER for c in json.loads(p.read_text())["cases"]]
    topo = lambda s: UIFOProblem(size=3, topology_seed=s).topology_string  # noqa: E731
    ctopo = {k: topo(s) for k, s in chal.items()}
    want = sorted({readout(t) for t in ctopo.values()})
    orbits = set().union(*(B.own_orbit(t) for t in list(ctopo.values()) + [c["topology"] for c in earlier]))
    seen = {e["topology"] for e in json.loads((F2 / "data/hx1-20261126/train-v1.json").read_text())["entries"]}
    seen |= {e["topology"] for e in B.load_library(str(F2 / "assets/lib-v4.json"))}
    reserved = set(chal.values()) | DIFO_PUBLIC | {c["topology_seed"] for c in earlier}
    rng = np.random.default_rng(META_SEED)
    kept, skipped = [], []
    while len(kept) < N:
        s = int(rng.integers(1, 2**31 - 1))
        if s in reserved:
            skipped.append((s, "reserved")); continue
        t = topo(s)
        if readout(t) not in want:
            skipped.append((s, f"readout {readout(t)}")); continue
        orb = B.own_orbit(t)
        if t in orbits or any(t in B.own_orbit(k["topology"]) for k in kept):
            skipped.append((s, "used orbit")); continue
        if orb & seen:
            skipped.append((s, "orbit in library/train")); continue
        kept.append(dict(case=f"f3-c{len(kept) + 1}", topology_seed=s, topology=t))
    ost = np.random.default_rng([META_SEED, 1])
    for k in kept:
        k["optimizer_seed"] = int(ost.integers(1, 2**31 - 1))
    out = dict(meta_seed=META_SEED, rule=__doc__.strip().splitlines()[3:8], challenge_readouts=want,
               excluded_earlier=[c["topology_seed"] for c in earlier], cases=kept, skipped=skipped)
    DATA.mkdir(parents=True, exist_ok=True)
    p = DATA / "fresh3-cases.json"
    assert not p.exists(), "fresh set 3 already drawn"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(want=want, cases=kept, n_skipped=len(skipped)), indent=1))


if __name__ == "__main__":
    main()
