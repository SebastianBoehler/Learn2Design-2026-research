"""Enumerate geometric routes only, in the fixed DX1 port convention."""
import csv
import json
from itertools import product
from pathlib import Path

from dfbench.problems.uifo.uifo_problem import topology_to_string
from differometor.setups import uifo

from lab.dx1 import opt as _setup_import_path
from lab.dx1.template import (
    OPP, SIDES, STEP, dbs_exit, entry_from_boundary, parse, refl, templates,
)

SEEDS = Path(".journal/day-review-20261011/fused2/data/official-round4/seeds.csv")


def edge_exit(cell, side, size=3):
    r, c = cell
    dr, dc = STEP[side]
    n = r + dr, c + dc
    if 1 <= n[0] <= size and 1 <= n[1] <= size:
        return n, OPP[side]
    return {"L": f"{r}0", "R": f"{r}{size+1}", "T": f"0{c}", "B": f"{size+1}{c}"}[side]


def trace(cells, start, target, center, blocked, allow_revisit):
    """Enumerate deterministic switch settings with no repeat input-port cycles."""
    def walk(state, seen, route, settings):
        if state == target:
            yield route, settings
            return
        if isinstance(state, str) or state in blocked:
            return
        x, i = state
        key = state if allow_revisit else x
        if x == center or key in seen:
            return
        ch = cells[x]
        if ch in "EFGH":
            decisions = [(dbs_exit(ch, i), None)]
        elif x in settings:
            turn = settings[x]
            decisions = [(refl(ch, i) if turn else OPP[i], turn)]
        else:
            decisions = [(OPP[i], False), (refl(ch, i), True)]
        for o, turn in decisions:
            if (x, o) in blocked:
                continue
            new = settings if turn is None else {**settings, x: turn}
            yield from walk(edge_exit(x, o), seen | {key}, route + [(x, i, o)], new)

    return walk(start, frozenset(), [], {})


def compatible(*routes):
    observed = {}
    for _, setting in routes:
        for cell, option in setting.items():
            if cell in observed and observed[cell] != option:
                return False
            observed[cell] = option
    return True


def route_count(topology, *, allow_revisit, allow_shared_cells):
    cells, boundary = parse(topology)
    starts = [k for k, kind in boundary.items() if kind == "L"]
    squeezers = [k for k, kind in boundary.items() if kind == "S"]
    reads = [k for k, kind in boundary.items() if kind in "DH"]
    out = []
    for center, ch in cells.items():
        if ch in "EFGH":
            continue
        for inner, laser, read in product(SIDES, starts, reads):
            arms = (OPP[inner], refl(ch, inner))
            output = OPP[arms[1]]
            blocked = {ab for a in arms if not isinstance(ab := edge_exit(center, a), str)}
            inp = tuple(trace(cells, entry_from_boundary(laser), (center, inner),
                              center, blocked, allow_revisit))
            outp = tuple(trace(cells, edge_exit(center, output), read, center,
                               blocked, allow_revisit))
            for pin, pout in product(inp, outp):
                if not compatible(pin, pout):
                    continue
                if not allow_shared_cells and {p[0] for p in pin[0]} & {p[0] for p in pout[0]}:
                    continue
                sq_routes = [
                    [s, route[0]]
                    for s in squeezers
                    for route in trace(cells, entry_from_boundary(s), (center, output),
                                       center, blocked, allow_revisit)
                    if compatible(pin, pout, route)
                ]
                out.append(dict(center=center, inp=inner, arms=arms, laser=laser, read=read,
                                path_in=pin[0], path_out=pout[0], possible_squeeze_routes=sq_routes))
    return out


if __name__ == "__main__":
    with SEEDS.open(newline="") as stream:
        seeds = [int(row["topology_seed"]) for row in csv.DictReader(stream)]
    result = {}
    for i, seed in enumerate(seeds, 1):
        _, _, centers, boundary = uifo(size=3, random=True, verbose=True, random_seed=seed)
        s = topology_to_string(centers, boundary, 3)
        ordinary = templates(s)
        independent = route_count(s, allow_revisit=False, allow_shared_cells=False)
        extended = route_count(s, allow_revisit=True, allow_shared_cells=True)
        assert len(ordinary) <= len(independent) <= len(extended)
        sq = [r for r in extended if r["possible_squeeze_routes"]]
        result[f"c{i}"] = dict(topology=s, seed=seed, dx1_count=len(ordinary),
                              independent_count=len(independent), extended_count=len(extended),
                              with_squeeze=len(sq), squeeze_example=(sq[0] if sq else None),
                              extended_example=(extended[0] if extended else None))
    print(json.dumps(result, indent=2))
