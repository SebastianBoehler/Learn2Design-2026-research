"""HX1 follow-up: draw ten fresh UIFO size-3 topologies for the fresh held-out test (Nov 27, 2026).

    .venv/bin/python lab/hx1/fresh_cases.py            # writes data/hx1-20261126/fresh-cases.json
Same public generator as the Round 3/4 tasks (``UIFOProblem(size=3, topology_seed=s)``). Seeds come from
``np.random.default_rng(20261127)`` and are kept when the readout matches the challenge tasks (one photodiode,
no homodyne), the seed is not a challenge seed or a difo-public seed, and the topology's C4 orbit differs from every
Round 3/4 task's. Optimizer seeds (for the S2fTX control only) come from a second stream of the same generator.
"""
import json, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cluster as C  # noqa: E402

META_SEED, N = 20261127, 10
DIFO_PUBLIC = {147374465, 751635400, 1092747224, 854759059}


def readout(topo):
    b = topo.split("-")[1]
    return b.count("D"), b.count("H")


def main():
    sys.path.insert(0, str(C.F2))
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    import s2ft_base as B
    chal = {}
    for r in ("r3", "r4"):
        for i, l in enumerate((C.F2 / f"{r}cases.txt").read_text().splitlines(), 1):
            chal[f"{r}-c{i}"] = int(l.split()[1])
    topo = lambda s: UIFOProblem(size=3, topology_seed=s).topology_string  # noqa: E731
    ctopo = {k: topo(s) for k, s in chal.items()}
    shapes = {k: readout(t) for k, t in ctopo.items()}
    orbits = set().union(*(B.own_orbit(t) for t in ctopo.values()))
    want = sorted(set(shapes.values()))
    rng = np.random.default_rng(META_SEED)
    kept, skipped = [], []
    while len(kept) < N:
        s = int(rng.integers(1, 2**31 - 1))
        if s in set(chal.values()) | DIFO_PUBLIC:
            skipped.append((s, "reserved")); continue
        t = topo(s)
        if readout(t) not in want:
            skipped.append((s, f"readout {readout(t)}")); continue
        if t in orbits:
            skipped.append((s, "challenge orbit")); continue
        kept.append(dict(case=f"fx-c{len(kept) + 1}", topology_seed=s, topology=t))
    ost = np.random.default_rng([META_SEED, 1])
    for k in kept:
        k["optimizer_seed"] = int(ost.integers(1, 2**31 - 1))
    out = dict(meta_seed=META_SEED, rule=__doc__.strip().splitlines()[-3:], challenge_readouts=want,
               challenge_topologies=ctopo, cases=kept, skipped=skipped)
    (C.DATA / "fresh-cases.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(want=want, cases=kept, skipped=skipped), indent=1))


if __name__ == "__main__":
    main()
