"""Design-space coverage of endpoints (the best feasible design of each run, result.json `best_bounded`).

* Distance: RMS distance in unit coordinates u = (x - lb) / (ub - lb) per topology — the measure CT1's hand-over uses
  for distinct points (global_phase.LINEAGE_MIN_U = 0.05). Bounds come from the public generator
  (UIFOProblem(size=3, topology_seed)), about a minute per topology, cached in fused2/data/lab/bounds/.
* Basins: endpoints of one topology linked when closer than 0.05 (single linkage); basins / endpoints = diversity.
* Power routes (--power): ST1's diagnostics (lab/st1/diagnose.py, CPU float64, slow) per endpoint, cached in
  fused2/data/lab/diag/. Coarse family across topologies = (components at the hard limit, legs > 3 MW, series pairs);
  route within a topology = the set of legs above 1 MW.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

from . import paths as P
from . import runs as RU

MIN_U = 0.05
PY = str(P.ROOT / ".venv/bin/python")
_BOUNDS_SNIPPET = ("import json,sys,numpy as np\nfrom dfbench.problems.uifo.uifo_problem import UIFOProblem\n"
                   "p=UIFOProblem(size=3, topology_seed=int(sys.argv[1]))\n"
                   "print('BOUNDS'+json.dumps(np.asarray(p.bounds).tolist()))")


def endpoints(batch=None, idea=None, extra_dirs=()):
    """[{label, case, topology_seed, loss, x}] from lab batches (pulled) and any raw dirs of other campaigns."""
    out = []
    for b, rs in RU.select(batch, idea).items():
        for r in rs:
            out += _read(P.RAW / b / r["key"] / "result.json", f"{b}/{r['key']}", r["case"])
    for d in extra_dirs:
        for p in sorted(Path(d).glob("*/result.json")):
            out += _read(p, f"{Path(d).name}/{p.parent.name}", p.parent.name)
    return out


def _read(p, label, case):
    if not p.exists():
        return []
    r = json.loads(p.read_text())
    if r.get("status") != "success" or not r.get("best_bounded"):
        return []
    return [dict(label=label, case=case, topology_seed=int(r["topology_seed"]), loss=r.get("best"), x=r["best_bounded"])]


def bounds(seed, compute=True):
    p = P.BOUNDS / f"{seed}.json"
    if p.exists():
        return np.asarray(json.loads(p.read_text()))
    if not compute:
        return None
    out = subprocess.run([PY, "-c", _BOUNDS_SNIPPET, str(seed)], capture_output=True, text=True, timeout=900,
                         cwd=P.F2)
    line = [l for l in out.stdout.splitlines() if l.startswith("BOUNDS")]
    if not line:
        raise RuntimeError(f"bounds for {seed} failed: {out.stderr[-500:]}")
    b = json.loads(line[0][6:])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(b))
    return np.asarray(b)


def unit(x, b):
    x = np.asarray(x, float)
    return np.clip((x - b[0]) / np.maximum(b[1] - b[0], 1e-300), 0, 1)


def basins(us, min_u=MIN_U):
    """Single-linkage clusters at min_u; returns cluster labels."""
    n, lab = len(us), list(range(len(us)))

    def find(i):
        while lab[i] != i:
            lab[i] = lab[lab[i]]
            i = lab[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            if np.sqrt(np.mean((us[i] - us[j]) ** 2)) < min_u:
                lab[find(i)] = find(j)
    return [find(i) for i in range(n)]


def coverage(eps, compute_bounds=True):
    by = {}
    for e in eps:
        by.setdefault((e["case"].rsplit("-s", 1)[0], e["topology_seed"]), []).append(e)
    out = {}
    for (case, seed), es in sorted(by.items()):
        b = bounds(seed, compute_bounds)
        rec = dict(n=len(es), losses=[e["loss"] for e in es], labels=[e["label"] for e in es])
        if b is not None and len(es) > 1:
            us = [unit(e["x"], b) for e in es]
            d = [float(np.sqrt(np.mean((us[i] - us[j]) ** 2))) for i in range(len(us)) for j in range(i + 1, len(us))]
            lab = basins(us)
            rec.update(n_basins=len(set(lab)), mean_dist=float(np.mean(d)), min_dist=float(np.min(d)),
                       max_dist=float(np.max(d)), basin_of=lab)
        elif b is None:
            rec["note"] = "no cached bounds (run with --bounds to compute, ~1 min per topology)"
        out[case] = rec
    return out


def power(eps):
    """ST1 diagnostics per endpoint (cached by topology seed and design hash)."""
    P.DIAG.mkdir(parents=True, exist_ok=True)
    rows, todo = {}, []
    for e in eps:
        k = diag_key(e)
        p = P.DIAG / f"{k}.json"
        if p.exists():
            rows[e["label"]] = json.loads(p.read_text())
        else:
            todo.append((k, e))
    if todo:
        inp = P.DIAG / "pending.jsonl"
        inp.write_text("".join(json.dumps(dict(label=k, case=e["case"], topology_seed=e["topology_seed"],
                                                    x=e["x"])) + "\n" for k, e in todo))
        out = subprocess.run([PY, str(P.ROOT / "lab/st1/diagnose.py"), str(inp)], capture_output=True, text=True,
                             timeout=7200, cwd=P.ROOT)
        got = {json.loads(l)["label"]: json.loads(l) for l in out.stdout.splitlines() if l.startswith("{")}
        for k, e in todo:
            if k in got:
                (P.DIAG / f"{k}.json").write_text(json.dumps(got[k]))
                rows[e["label"]] = got[k]
    fam = {}
    for lab, d in rows.items():
        key = f"hard@limit={d['n_hard_at_limit']} legs>3MW={d['legs_gt3MW']} series3={d['series3']}"
        fam.setdefault(key, []).append(lab)
    routes = {lab: sorted(leg for leg, mw in zip(d["top_legs"], d["top_leg_MW"]) if mw > 1.0) for lab, d in rows.items()}
    return dict(families={k: len(v) for k, v in sorted(fam.items(), key=lambda kv: -len(kv[1]))}, members=fam,
                routes=routes, diagnosed=len(rows), missing=[e["label"] for k, e in todo if e["label"] not in rows])


def diag_key(e):
    return f"{e['topology_seed']}-{hashlib.sha256(json.dumps(e['x']).encode()).hexdigest()[:16]}"


def route_basins(eps):
    """Basins by power route, from cached ST1 diagnostics only (run `lab explore --design --power` to fill the cache).
    In unit space every 1200 s endpoint is its own basin; two endpoints share a route basin when the same set of legs
    carries more than 1 MW and they share the coarse family (components at the hard limit, legs > 3 MW, series)."""
    by = {}
    for e in eps:
        p = P.DIAG / f"{diag_key(e)}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        route = tuple(sorted(leg for leg, mw in zip(d.get("top_legs", []), d.get("top_leg_MW", [])) if mw > 1.0))
        fam = (d.get("n_hard_at_limit"), d.get("legs_gt3MW"), d.get("series3"))
        by.setdefault(e["case"].rsplit("-s", 1)[0], []).append((fam, route))
    return {case: dict(n=len(v), n_basins=len(set(v))) for case, v in by.items()}


def text(cov, pw=None):
    lines = ["design space: endpoints per topology (RMS unit distance; basins linked below 0.05)"]
    for case, r in cov.items():
        if "n_basins" in r:
            lines.append(f"  {case}: {r['n']} endpoints, {r['n_basins']} basins, distance mean {r['mean_dist']:.3f} "
                         f"(min {r['min_dist']:.3f}, max {r['max_dist']:.3f}); losses "
                         + " ".join(f"{x:+.3f}" for x in r["losses"] if x is not None))
        else:
            lines.append(f"  {case}: {r['n']} endpoint(s){'; ' + r['note'] if 'note' in r else ''}")
    if pw:
        lines.append(f"power-route families ({pw['diagnosed']} endpoints diagnosed):")
        lines += [f"  {k}: {n}" for k, n in pw["families"].items()]
    return "\n".join(lines)
