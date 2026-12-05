"""LIB6 harvest set: 96 fresh UIFO size-3 topologies for building lib-v6 (Dec 5, 2026), 48 of them circulator-poor.

    .venv/bin/python lab/lib6/harvest_cases.py [--set 2]   # writes data/lib6-20261205/harvest[2]-cases.json (refuses to redraw)
Strata: 48 topologies with at most 3 directional-beamsplitter (E-H) interior cells, 48 unrestricted (the approach
review found the residual gap largest on circulator-poor Round-4 cases). Exclusions as fresh set 4 (below), with fresh
set 4 and the dev cases added to the earlier sets.
Rule as lab/hx3/fresh_cases3.py (public generator ``UIFOProblem(size=3, topology_seed=s)``, readout as in the
challenge tasks, not a challenge or difo-public seed, C4 orbit outside every Round 3/4 task and fresh sets 1-3),
plus: no design on the orbit in lib-v5 (DL1, a superset of lib-v4) or train-v1.json; the seed appears nowhere in
our data (every "seed"/"topology_seed" value under fused2/data and every *topos.txt / r*cases.txt line); the
topology string (or a quarter turn) appears nowhere in our data. Optimizer seeds come from a second stream.
"""
import json, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/lib6-20261205"
N, N_POOR, MAX_DIRBS = 96, 48, 3
# set 1: lib-v6 harvest (Dec 5); set 2: lib-v7 harvest (Dec 6, excludes set 1)
SETS = {1: (2026120501, "harvest-cases.json", "h6"), 2: (2026120601, "harvest2-cases.json", "h7")}
SET = int(sys.argv[sys.argv.index("--set") + 1]) if "--set" in sys.argv else 1
META_SEED, OUTNAME, PREFIX = SETS[SET]
LAB_RAW = F2 / "data/lab/raw"
DIFO_PUBLIC = {147374465, 751635400, 1092747224, 854759059}
EARLIER = [F2 / "data/hx1-20261126/fresh-cases.json", F2 / "data/hx2-20261127/test-cases.json",
           F2 / "data/hx3-20261128/fresh3-cases.json",
           F2 / "data/hx4-20261128/fresh4-cases.json", F2 / "data/hx4-20261128/dev-cases.json"]
if SET >= 2:
    EARLIER.append(F2 / "data/lib6-20261205/harvest-cases.json")
SEED_RE = re.compile(rb'"(?:topology_)?seed": ?(\d+)')
TOPO_RE = re.compile(rb'"([A-Z]{9}-[A-Z]{10,14})"')


def n_dirbs(topo):
    return sum(topo.split("-")[0].count(k) for k in "EFGH")


def readout(topo):
    b = topo.split("-")[1]
    return b.count("D"), b.count("H")


def used_in_data(skip=DATA):
    """Every seed and topology string recorded anywhere under fused2/data (except our own dir) and the topo lists."""
    seeds, topos = set(), set()
    for p in (F2 / "data").rglob("*"):
        if not p.is_file() or skip in p.parents or p.suffix not in (".json", ".jsonl", ".txt"):
            continue
        if LAB_RAW in p.parents:  # lab runs use only the dev, fresh-4 and Round-4 case sets, excluded explicitly above
            continue
        b = p.read_bytes()
        seeds |= {int(x) for x in SEED_RE.findall(b)}
        topos |= {x.decode() for x in TOPO_RE.findall(b)}
    for p in list(F2.glob("*topos.txt")) + list(F2.glob("r*cases.txt")) + list((F2 / "data").glob("*topos.txt")):
        for l in p.read_text().split():
            if l.isdigit():
                seeds.add(int(l))
    return seeds, topos


def main():
    sys.path.insert(0, str(F2))
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    import s2ft_base as B
    chal = {}
    for r in ("r3", "r4"):
        for i, l in enumerate((F2 / f"{r}cases.txt").read_text().splitlines(), 1):
            chal[f"{r}-c{i}"] = int(l.split()[1])
    earlier = [c for p in EARLIER for c in json.loads(p.read_text())["cases"]]
    from differometor.setups import uifo
    from dfbench.problems.uifo.uifo_problem import topology_to_string

    def topo(s):  # same seeded draw as UIFOProblem(size=3, topology_seed=s).topology_string, without the problem build
        _, _, c, b = uifo(size=3, mode="space_modulation", random=True, verbose=True, random_seed=s)
        return topology_to_string(c, b, 3)
    assert topo(354802137) == "BHGBCGGFF-LLLSSLSSSLHL", "fast topology draw differs from UIFOProblem (fresh set 4 f4-c1)"
    ctopo = {k: topo(s) for k, s in chal.items()}
    want = sorted({readout(t) for t in ctopo.values()})
    data_seeds, data_topos = used_in_data()
    seen = {e["topology"] for e in json.loads((F2 / "data/hx1-20261126/train-v1.json").read_text())["entries"]}
    seen |= {e["topology"] for e in B.load_library(str(F2 / "data/assets/lib-v5.json"))}
    seen |= data_topos | set(ctopo.values()) | {c["topology"] for c in earlier if "topology" in c}
    reserved = set(chal.values()) | DIFO_PUBLIC | {c["topology_seed"] for c in earlier} | data_seeds
    rng = np.random.default_rng(META_SEED)
    kept, skipped = [], []
    while len(kept) < N:
        s = int(rng.integers(1, 2**31 - 1))
        if s in reserved:
            skipped.append((s, "seed used")); continue
        t = topo(s)
        if readout(t) not in want:
            skipped.append((s, f"readout {readout(t)}")); continue
        poor = sum(n_dirbs(k["topology"]) <= MAX_DIRBS for k in kept)
        if n_dirbs(t) > MAX_DIRBS and len(kept) - poor >= N - N_POOR:
            skipped.append((s, "rich stratum full")); continue
        orb = B.own_orbit(t)
        if orb & seen or any(t in B.own_orbit(k["topology"]) for k in kept):
            skipped.append((s, "orbit used")); continue
        kept.append(dict(case=f"{PREFIX}-c{len(kept) + 1}", topology_seed=s, topology=t, n_dirbs=n_dirbs(t)))
    ost = np.random.default_rng([META_SEED, 1])
    for k in kept:
        k["optimizer_seed"] = int(ost.integers(1, 2**31 - 1))
    out = dict(meta_seed=META_SEED, rule=__doc__.strip().splitlines()[2:], challenge_readouts=want,
               n_seeds_excluded=len(reserved), n_topologies_excluded=len(seen), cases=kept, skipped=skipped)
    DATA.mkdir(parents=True, exist_ok=True)
    p = DATA / OUTNAME
    assert not p.exists(), "harvest set already drawn"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(want=want, cases=kept, n_skipped=len(skipped)), indent=1))


if __name__ == "__main__":
    main()
