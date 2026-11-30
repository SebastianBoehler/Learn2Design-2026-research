"""PB1 readout (pre-registered in docs/research/2026-11-30-pb1-protocol.md).

    .venv/bin/python -m lab.pb1.readout [--diag]     # reads data/pb1-20261130/batches.json, writes readout.json/.txt

batches.json: {"<arm>": "<lab batch>"}; runs are read from data/lab/raw/<batch>/<case>-s<seed>/result.json.
Values: official = result.json best (official limits, 200 min); relaxed = pb1.relaxed_best (explore at margin K). Official value at 45 min.
Contrasts are paired over cases: mean, bootstrap 95 % CI (10,000 resamples, seed 0) and wins (first arm deeper).
--diag runs lab/st1/diagnose.py on the relaxed and final designs and on our best-ever endpoint (CPU) and adds routing:
components above 3.5 MW, legs > 1 MW, series pairs, hard-power share on circulator cells and the power-share overlap
with our best-ever endpoint (lab basins' `share` criterion).
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / ".journal/day-review-20261011/fused2/data"
OUT = D / "pb1-20261130"
CONTRASTS = [("RES-K100", "RES-K1"), ("UNI-K100", "RES-K1"), ("LIB-K100", "LIB-K1"), ("RES-K1", "LIB-K1")]
BOUND = {4.0: 0.5 * np.log10(4.0), 100.0: 0.5 * np.log10(100.0)}


def boot(d, n=10000, seed=0):
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    m = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return dict(mean=float(d.mean()), lo=float(np.quantile(m, 0.025)), hi=float(np.quantile(m, 0.975)),
                wins=int((d < 0).sum()), n=int(len(d)))


def load_arm(batch):
    out = {}
    for f in sorted((D / "lab/raw" / batch).glob("*/result.json")):
        r = json.loads(f.read_text())
        case = f.parent.name.rsplit("-s", 1)[0]
        pb = r.get("pb1") or {}
        ex = json.loads((f.parent / "explore/result.json").read_text()) if (f.parent / "explore/result.json").exists() else {}
        at = {s: min([v for t, v in ex.get("curve") or [] if t <= s], default=None) for s in (900, 1800)}
        out[case] = dict(explore15=at[900], explore30=at[1800], official=r.get("best") if r.get("status") == "success" else None,
                         relaxed=pb.get("relaxed_best"), margin=pb.get("explore_margin"), x=r.get("best_bounded"),
                         x_relaxed=pb.get("relaxed_best_bounded"), topology_seed=r["topology_seed"],
                         phases=[(p["name"], p.get("best")) for p in pb.get("phases", [])])
    return out


def paired(a, b, key_a="official", key_b="official"):
    cases = sorted(set(a) & set(b), key=lambda c: int(c.split("c")[-1]))
    d = [a[c][key_a] - b[c][key_b] for c in cases if a[c][key_a] is not None and b[c][key_b] is not None]
    return boot(d) if d else None


def cell_share(diag, topology):
    """Share of hard-side MW on components of circulator cells (mirrors m?xy and centerxy of interior cell xy)."""
    kinds = {f"{r}{c}": topology[3 * (r - 1) + (c - 1)] in "EFGH" for r in (1, 2, 3) for c in (1, 2, 3)}
    tot = circ = 0.0
    for comp, mw in diag.get("hard_MW") or []:
        cell = comp[-2:] if comp.startswith(("ml", "mr", "mt", "mb", "center")) else None
        tot += mw
        circ += mw if cell in kinds and kinds[cell] else 0.0
    return circ / tot if tot else None


def diagnose(rows):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
        fh.write("".join(json.dumps(r) + "\n" for r in rows))
    p = subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "lab/st1/diagnose.py"), fh.name],
                       capture_output=True, text=True, env={"JAX_PLATFORMS": "cpu", "PATH": "/usr/bin:/bin"})
    return [json.loads(l) for l in p.stdout.splitlines() if l.startswith("{")]


def routing(arms):
    from lab.agentkit.basins import overlap
    topo = {json.loads(l)["topology_seed"]: json.loads(l)["topology"]
            for l in (D / "lab/atlas/topologies.jsonl").read_text().splitlines()}
    starts = {s["case"]: s for s in map(json.loads, (D / "st1-20261128/starts.jsonl").read_text().splitlines())}
    rows = [dict(label="bestever", case=c, topology_seed=s["topology_seed"], x=s["best_bounded"]) for c, s in starts.items()]
    for arm, runs in arms.items():
        for c, r in runs.items():
            for kind in ("x", "x_relaxed"):
                if r.get(kind):
                    rows.append(dict(label=f"{arm}|{kind}", case=c, topology_seed=r["topology_seed"], x=r[kind]))
    diag = diagnose(rows)
    ref = {d["case"]: d for d in diag if d["label"] == "bestever"}
    out = []
    for d in diag:
        t = topo.get(d["topology_seed"], "")
        out.append(dict(label=d["label"], case=d["case"], loss=d.get("loss"), feasible=d.get("feasible"),
                        n_gt_3p5MW=sum(mw > 3.5 for _, mw in d.get("hard_MW") or []), legs_gt1MW=d.get("legs_gt1MW"),
                        legs_gt3MW=d.get("legs_gt3MW"), series3=d.get("series3"), circ_share=cell_share(d, t),
                        overlap_bestever=overlap(d, ref[d["case"]]) if d["case"] in ref else None))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--diag", action="store_true")
    a = ap.parse_args(argv)
    batches = json.loads((OUT / "batches.json").read_text())
    arms = {k: load_arm(b) for k, b in batches.items()}
    best_ever = {s["case"]: dict(official=s["best"]) for s in map(json.loads, (D / "st1-20261128/starts.jsonl")
                                                                      .read_text().splitlines())}
    rep = dict(batches=batches, arms={}, contrasts={}, vs_bestever={})
    for k, runs in arms.items():
        v = [r["official"] for r in runs.values() if r["official"] is not None]
        rx = [r["relaxed"] for r in runs.values() if r["relaxed"] is not None]
        e15 = [r["explore15"] for r in runs.values() if r.get("explore15") is not None]
        e30 = [r["explore30"] for r in runs.values() if r.get("explore30") is not None]
        rep["arms"][k] = dict(n=len(runs), n_ok=len(v), explore15_mean=float(np.mean(e15)) if e15 else None,
                              explore30_mean=float(np.mean(e30)) if e30 else None, n_e15=len(e15), official_mean=float(np.mean(v)) if v else None,
                              relaxed_mean=float(np.mean(rx)) if rx else None, per_case=runs and {
                                  c: dict(official=r["official"], relaxed=r["relaxed"], e15=r["explore15"], e30=r["explore30"]) for c, r in runs.items()})
        rep["vs_bestever"][k] = paired(runs, best_ever)
    for x, y in CONTRASTS:
        if x in arms and y in arms:
            m = next((r["margin"] for r in arms[x].values() if r.get("margin")), None)
            rep["contrasts"][f"{x} - {y}"] = dict(official=paired(arms[x], arms[y]),
                                                  relaxed_vs_official=paired(arms[x], arms[y], "relaxed", "official"),
                                                  power_bound=-BOUND.get(m, float("nan")) if m else None)
    if a.diag:
        rep["routing"] = routing(arms)
    (OUT / "readout.json").write_text(json.dumps(rep, indent=1))
    lines = [f"{k}: n={v['n']} ok={v['n_ok']} explore@15 {v['explore15_mean']} ({v['n_e15']}) @30 {v['explore30_mean']} "
             f"official {v['official_mean']} relaxed {v['relaxed_mean']}"
             for k, v in rep["arms"].items()]
    lines += [f"{k}: {v}" for k, v in rep["contrasts"].items()] + [f"{k} - bestever: {v}" for k, v in rep["vs_bestever"].items()]
    (OUT / "readout.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
