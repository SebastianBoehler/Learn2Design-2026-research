"""Case studies of single designs: light-mirror detuning, mass/power scaling, optomechanical stability.

    PYTHONPATH=<differometor-fast>/src .venv/bin/python -m lab.mechanism.case --ids t1A-29_166-c8 ... \
        --dirs D/broadband D/t1 --out D/cases.jsonl [--no-stability]

Losses are the sensitivity loss (penalty reported separately), so scaled designs that break a power cap
still report their physics; `feasible` flags them.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.mechanism import core
from lab.mechanism.metrics import load

PASSIVE_MASS = 1e30  # 1e9 kg still has ~Hz optical-spring modes at MW powers; 1e30 is passive optics


def lorentz_detuning(p_op, p_max):
    """|delta| / gamma of a Lorentzian resonance from operating vs peak power."""
    return float(np.sqrt(max(p_max / max(p_op, 1e-30) - 1.0, 0.0)))


def scans(problem, probe, s):
    idx = core.pair_index(problem)
    x = np.asarray(s["x"], float)
    comps, _ = core.components(problem)
    order = [n for n, _, _ in comps]
    light = [
        c
        for c in s["components"]
        if c["kind"] != "dbs" and c["mass"] is not None and c["mass"] < 0.1 and c["power"] > 1e4
    ]
    rows, labels = [x], [("base", None)]
    offs = np.r_[-np.logspace(-1, -7, 13), 0, np.logspace(-7, -1, 13)]
    for c in light:
        j = idx[(c["name"], "tuning")]
        for o in offs:
            y = x.copy()
            y[j] += o
            rows.append(y)
            labels.append(("tune", c["name"], float(o)))
    masses = [(c, j) for (c, q), j in idx.items() if q == "mass"]
    for fac in (0.5, 2.0, 4.0, 10.0, 100.0):
        y = x.copy()
        for _, j in masses:
            if x[j] < 1.0:
                y[j] *= fac
        rows.append(y)
        labels.append(("light_mass", fac))
    for fac in (0.1, 10.0):
        y = x.copy()
        for _, j in masses:
            if x[j] >= 1.0:
                y[j] *= fac
        rows.append(y)
        labels.append(("heavy_mass", fac))
    pw = [j for (c, q), j in idx.items() if q == "power"]
    for fac in (0.5, 0.9, 0.99, 1.01):
        y = x.copy()
        y[pw] *= fac
        rows.append(y)
        labels.append(("laser", fac))
    out = probe(np.array(rows))
    base = float(out["loss"][0])
    res = dict(id=s["id"], loss=base, light=[], scaling=[])
    for c in light:
        k = order.index(c["name"])
        sel = [i for i, l in enumerate(labels) if l[0] == "tune" and l[1] == c["name"]]
        p = out["comp_power"][sel, k]
        o = np.array([labels[i][2] for i in sel])
        res["light"].append(
            dict(
                name=c["name"],
                mass=c["mass"],
                power=c["power"],
                R=c["R"],
                detuning_over_gamma=lorentz_detuning(c["power"], float(p.max())),
                peak_offset_deg=float(o[np.argmax(p)]),
                scan_offsets=o.tolist(),
                scan_power=p.tolist(),
                scan_loss=out["loss"][sel].tolist(),
            )
        )
    for i, l in enumerate(labels):
        if l[0] in ("light_mass", "heavy_mass", "laser"):
            res["scaling"].append(
                dict(kind=l[0], factor=l[1], dloss=float(out["loss"][i]) - base, feasible=bool(out["feasible"][i]))
            )
    return res


def stability(problem, s):
    from lab.mechanism import stability as S

    det = S.make_det(problem)
    idx = core.pair_index(problem)
    x = np.asarray(s["x"], float)
    xp = x.copy()
    for (c, q), j in idx.items():
        if q == "mass":
            xp[j] = PASSIVE_MASS
    out = {}
    for name, xx in (("passive", xp), ("design", x)):
        for side in (1, -1):
            out[f"{name}_{side:+d}"] = S.winding(
                det, xx, fmax=5e3, gmin=0.05, gmax=2e3, side=side, n=1024, max_refine=10
            )
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="+", required=True)
    ap.add_argument("--dirs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-stability", action="store_true")
    a = ap.parse_args()
    summ = load(a.dirs)
    done = set()
    if Path(a.out).exists():
        done = {json.loads(l)["id"] for l in open(a.out)}
    for i in a.ids:
        if i in done or i not in summ:
            continue
        s = summ[i]
        t0 = time.time()
        problem = core.build_problem(s["topology_seed"], s["band"])
        res = scans(problem, core.make_probe(problem), s)
        if not a.no_stability:
            res["stability"] = stability(problem, s)
        with open(a.out, "a") as fh:
            fh.write(json.dumps(res) + "\n")
        print(i, f"{time.time() - t0:.0f}s", res.get("stability"), flush=True)


if __name__ == "__main__":
    main()
