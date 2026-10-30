"""Aggregate the stability rows into per-arm summary and per-design tables (markdown on stdout).

.venv/bin/python -m lab.stability.report --dir .journal/day-review-20261011/fused2/data/stability-20261021
"""

from __future__ import annotations

import argparse
import glob
import json
from collections import defaultdict

import numpy as np

ARMS = ["R3", "fac1", "t1A", "t2A", "t1B", "t1C", "rob0.9", "GraviTune"]


def load(d):
    rows = {}
    for fn in sorted(glob.glob(f"{d}/*.jsonl")):
        if fn.endswith("control_cost.jsonl"):
            continue
        for l in open(fn):
            if l.strip():
                r = json.loads(l)
                rows[r["id"]] = r
    return list(rows.values())


def fmt_fc(r):
    if not r.get("Z"):
        return "-"
    return "none <= 1e5" if r.get("fc_min") is None else f"{r['fc_min']:g}"


def growth(r):
    if not r.get("Z"):
        return "-"
    return f"{(r.get('growth') or {}).get('max_growth', float('nan')):.3g}"


def summary(rows):
    by = defaultdict(list)
    for r in rows:
        if "error" not in r:
            by[r["arm"]].append(r)
    print(
        "| arm | n | loss median | unstable designs | Z median (range) | static | Z median, 0.1 Hz pendulum "
        "/ Q = 100 | max growth median [1/s] | local loop <= 100 Hz stabilises | damping alone stabilises |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|")
    for a in ARMS:
        rs = by.get(a, [])
        if not rs:
            continue
        Z = np.array([r["Z"] for r in rs])
        g = [r["growth"]["max_growth"] for r in rs if r.get("Z") and r.get("growth")]
        lc = sum(1 for r in rs if r.get("Z") and r.get("fc_min") is not None and r["fc_min"] <= 100)
        do = sum(1 for r in rs if r.get("Z") and any(c["Z"] == 0 for c in r.get("damping_only", [])))
        print(
            f"| {a} | {len(rs)} | {np.median([r['loss'] for r in rs]):+.2f} | {np.sum(Z > 0)}/{len(rs)} | "
            f"{np.median(Z):g} ({Z.min()}-{Z.max()}) | {sum(r['static'] for r in rs)} | "
            f"{np.median([r['Z_fp0.1'] for r in rs]):g} / {np.median([r['Z_Q100'] for r in rs]):g} | "
            f"{np.median(g) if g else 0:.3g} | {lc}/{np.sum(Z > 0)} | "
            f"{do}/{np.sum(Z > 0)} |"
        )


def table(rows):
    print(
        "| design | band | loss | coupled | Z | static | growth [1/s] | Z light rigid / heavy rigid "
        "| strongest springs (name, kg, f_spring Hz, +restoring/-anti, [Z if rigid]) | min local fc [Hz] |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (ARMS.index(r["arm"]) if r["arm"] in ARMS else 99, r.get("loss", 0))):
        if "error" in r:
            print(f"| {r['id']} | {r.get('band')} | error | | | | | | {r['error'][:60]} | |")
            continue
        g = r.get("groups", {})
        inv = r.get("involved", [])[:3]  # strongest loop gain first; Z without it in brackets
        springs = (
            "; ".join(
                f"{i['name']} {i['mass']:.3g} {i['f_spring']:.3g} {'+' if i['K0'] < 0 else '-'} [{i['Z_without']}]"
                for i in inv
            )
            or "-"
        )
        print(
            f"| {r['id']} | {r.get('band') or 'broad'} | {r['loss']:+.3f} | {r['n_coupled']} | {r['Z']} | "
            f"{'yes' if r['static'] else 'no'} | {growth(r)} | {g.get('light_rigid', '-')} / "
            f"{g.get('heavy_rigid', '-')} | {springs} | {fmt_fc(r)} |"
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    a = ap.parse_args()
    rows = load(a.dir)
    summary(rows)
    print()
    table(rows)


if __name__ == "__main__":
    main()
