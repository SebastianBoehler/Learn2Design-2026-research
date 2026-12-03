"""Boundary composition (L/S/D/H) of the ten official Round-4 topologies, with leader and our per-case scores."""
import csv
from dfbench.problems.uifo.uifo_problem import UIFOProblem
R4 = ".journal/day-review-20261011/fused2/data/official-round4/"
cases = [l.split() for l in open(R4 + "r4cases.txt") if l.strip()]
runs = list(csv.DictReader(open(R4 + "runs.csv")))
seeds = list(csv.DictReader(open(R4 + "seeds.csv")))
print(seeds[0])
for c, t, o in cases:
    p = UIFOProblem(size=3, topology_seed=int(t))
    s = p.topology_string; ctr, bnd = s.split("-")
    print(f"c{c} {s} S={bnd.count('S')} L={bnd.count('L')} D={bnd.count('D')} H={bnd.count('H')} n_params={p.n_params}")
