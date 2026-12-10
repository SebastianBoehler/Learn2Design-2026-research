"""Talk figure data: loss along one tuning around its lock on a deep 4-h endpoint, and the tuning census.

Endpoint: lab batch b141-i072-r4-leo, case r4-c1 (official Round-4 topology and seed), best feasible design.
Scan: each of the 3 locked tunings with the largest loss rise at +-0.01 deg, swept over +-0.05 deg, all other settings
fixed, stock UIFOProblem objective on CPU. Census: tuning distance to the nearest multiple of 180 deg over every
lib-v6 entry with loss < -0.6 (one orientation per design).
Run: .venv/bin/python docs/talk-20261211/workshop-presentation/evidence/lock_scan.py -> evidence/lock_scan.json
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from lab.dl1 import harvest as DL  # noqa: E402

F2 = DL.F2
RUN = F2 / "data/lab/raw/b141-i072-r4-leo/r4-c1-s506450585/result.json"
r = json.loads(RUN.read_text())
P = DL.problem(int(r["topology_seed"]))
x0 = np.asarray(r["best_bounded"], float)
f = lambda x: float(np.asarray(P.objective_function(x)).ravel()[0])  # noqa: E731
L0 = f(x0)
names = [DL.pair_key(q) for q in P.optimization_pairs]
tun = [i for i, n in enumerate(names) if n.strip("'").endswith("tuning")]
dist = lambda v: abs(((v + 90) % 180) - 90)  # noqa: E731
locked = [i for i in tun if dist(x0[i]) < 0.01]
rise = []
for i in locked:
    x = x0.copy(); x[i] += 0.01
    rise.append((f(x) - L0, i))
pick = [i for _, i in sorted(rise, reverse=True)[:3]]
grid = np.round(np.linspace(-0.05, 0.05, 41), 5)
scans = []
for i in pick:
    ys = []
    for d in grid:
        x = x0.copy(); x[i] += d
        ys.append(f(x))
    scans.append(dict(param=names[i], value=float(x0[i]), loss=ys))
lib = json.loads((F2 / "data/assets/lib-v6.json").read_text())["entries"]
seen, census = set(), []
for e in lib:
    if e["loss"] >= -0.6 or (e.get("source"), e["loss"]) in seen:
        continue
    seen.add((e.get("source"), e["loss"]))
    census += [dist(v) for k, v in e["kv"].items() if k.strip("'").endswith("tuning")]
c = np.array(census)
out = dict(run=str(RUN.relative_to(F2)), best=r["best"], loss_x0=L0, n_tunings=len(tun), n_locked=len(locked),
           rise_at_001=sorted([round(a, 4) for a, _ in rise], reverse=True), grid_deg=grid.tolist(), scans=scans,
           census=dict(n_designs=len(seen), n_tunings=len(c), within_001=float((c < 0.01).mean()),
                       within_01=float((c < 0.1).mean()), within_1=float((c < 1).mean()),
                       hist_edges_log10=np.arange(-6, 2.01, 0.5).tolist(),
                       hist=np.histogram(np.log10(np.maximum(c, 1e-6)), np.arange(-6, 2.01, 0.5))[0].tolist()))
dst = Path(__file__).parent / "lock_scan.json"
dst.write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k not in ("scans", "grid_deg")}, indent=1))

# fine scan of the most sensitive tuning: +-0.004 deg in 0.0002 deg steps
i = pick[0]
fine = np.round(np.linspace(-0.004, 0.004, 41), 6)
fy = []
for d in fine:
    x = x0.copy(); x[i] += d
    fy.append(f(x))
out["fine"] = dict(param=names[i], grid_deg=fine.tolist(), loss=fy)
dst.write_text(json.dumps(out, indent=1))
print("fine", " ".join(f"{a:+.4f}:{b:.2f}" for a, b in zip(fine, fy)))
