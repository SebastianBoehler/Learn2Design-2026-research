"""HX2 test set: ten more fresh UIFO size-3 topologies, disjoint from the challenge tasks and from HX1's fresh set.

    .venv/bin/python lab/hx2/fresh_cases2.py        # writes data/hx2-20261127/test-cases.json
Same rule as lab/hx1/fresh_cases.py (public generator ``UIFOProblem(size=3, topology_seed=s)``, readout as in the
challenge tasks, not a challenge or difo-public seed, C4 orbit outside every Round 3/4 task) with a new meta seed and
two more exclusions: HX1's fresh seeds and their C4 orbits. Optimizer seeds (S2fTX control only) from a second stream.
"""
import json, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sites as S  # noqa: E402

META_SEED, N = 20261128, 10
DIFO_PUBLIC = {147374465, 751635400, 1092747224, 854759059}


def readout(topo):
    b = topo.split("-")[1]
    return b.count("D"), b.count("H")


def main():
    sys.path.insert(0, str(S.F2))
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    import s2ft_base as B
    chal = {}
    for r in ("r3", "r4"):
        for i, l in enumerate((S.F2 / f"{r}cases.txt").read_text().splitlines(), 1):
            chal[f"{r}-c{i}"] = int(l.split()[1])
    fresh1 = json.loads((S.F2 / "data/hx1-20261126/fresh-cases.json").read_text())["cases"]
    topo = lambda s: UIFOProblem(size=3, topology_seed=s).topology_string  # noqa: E731
    ctopo = {k: topo(s) for k, s in chal.items()}
    want = sorted({readout(t) for t in ctopo.values()})
    used_t = list(ctopo.values()) + [c["topology"] for c in fresh1]
    orbits = set().union(*(B.own_orbit(t) for t in used_t))
    reserved = set(chal.values()) | DIFO_PUBLIC | {c["topology_seed"] for c in fresh1}
    rng = np.random.default_rng(META_SEED)
    kept, skipped = [], []
    while len(kept) < N:
        s = int(rng.integers(1, 2**31 - 1))
        if s in reserved:
            skipped.append((s, "reserved")); continue
        t = topo(s)
        if readout(t) not in want:
            skipped.append((s, f"readout {readout(t)}")); continue
        if t in orbits or any(t in B.own_orbit(k["topology"]) for k in kept):
            skipped.append((s, "used orbit")); continue
        kept.append(dict(case=f"tx-c{len(kept) + 1}", topology_seed=s, topology=t))
    ost = np.random.default_rng([META_SEED, 1])
    for k in kept:
        k["optimizer_seed"] = int(ost.integers(1, 2**31 - 1))
    out = dict(meta_seed=META_SEED, rule=__doc__.strip().splitlines()[2:5], challenge_readouts=want,
               excluded_fresh1=[c["topology_seed"] for c in fresh1], cases=kept, skipped=skipped)
    S.DATA.mkdir(parents=True, exist_ok=True)
    p = S.DATA / "test-cases.json"
    assert not p.exists(), "test set already drawn"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(want=want, cases=kept, skipped=skipped), indent=1))


if __name__ == "__main__":
    main()
