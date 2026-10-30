"""Scenario losses from run.py outputs: competition model -> realistic losses -> classical budget (Oct 21).

    PYTHONPATH=. .venv/bin/python -m lab.realistic_noise.analyse --dir DIR --out DIR/summary.json

Every scenario recomputes the Voyager reference (differometor's `voyager` setup on the same grid) under
the same assumptions; loss = mean log10(S / S_ref) as in dfbench. `vs_comp_ref` keeps the competition's
reference (how deep the design is in absolute terms against the idealised Voyager).
"""

from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np

from lab.realistic_noise.budget import GROUPS, Budget, beam_feasible

ETA = 0.90  # photodetector quantum efficiency in the realistic scenarios
SEISMIC = ("seismic", "newtonian")
# name: (variant, eta, classical groups)
SCENARIOS = {
    "a_competition": ("comp", 1.0, ()),
    "loss10ppm": ("l10", 1.0, ()),
    "loss15ppm": ("l15", 1.0, ()),
    "loss20ppm": ("l20", 1.0, ()),
    "loss30ppm": ("loss", 1.0, ()),
    "v_voyager_optics": ("v10", 0.95, ()),
    "v_voyager_optics+classical": ("v10", 0.95, GROUPS),
    "eta90": ("comp", ETA, ()),
    "inj10": ("inj", 1.0, ()),
    "b_realistic_optics": ("real", ETA, ()),
    "classical_only": ("comp", 1.0, GROUPS),
    "b+coating": ("real", ETA, ("coating",)),
    "b+substrate": ("real", ETA, ("substrate",)),
    "b+suspension": ("real", ETA, ("suspension",)),
    "b+seismic_nn": ("real", ETA, SEISMIC),
    "c_full": ("real", ETA, GROUPS),
}
FBINS = [(4, 8), (20, 50), (50, 200), (200, 1000), (1000, 5000)]


def curves(a, variant, eta, groups, budget):
    """Total strain ASD and its parts for one stored design under one scenario."""
    g = lambda k: a[f"{variant}/{k}"]
    T, q, vac = g("T"), g("q"), g("vac")
    q_eff = np.sqrt(q**2 + (1 - eta) / eta * vac**2)
    parts = dict(quantum=q_eff / T, laser=np.sqrt(g("a") ** 2 + g("f") ** 2) / T)
    if groups:
        gains = dict(zip(a["names"], g("gain")))
        masses = dict(zip(a["names"], a["masses"]))
        parts.update(budget.strain_terms(a["freqs"], gains, T, masses, groups))
    total = np.sqrt(sum(v**2 for v in parts.values()))
    return total, parts


def dominant_optics(a, budget, n=3):
    gains = dict(zip(a["names"], a["real/gain"]))
    masses = dict(zip(a["names"], a["masses"]))
    po = budget.per_optic(a["freqs"], gains, a["real/T"], masses)
    rank = sorted(po, key=lambda k: -np.mean(np.log10(po[k] + 1e-300)))
    return [dict(name=k, mass=float(masses[k]), mean_log10=float(np.mean(np.log10(po[k] + 1e-300)))) for k in rank[:n]]


def beam_check(a, budget, min_mass_power=None):
    bad = []
    for name, m, L in zip(a["names"], a["masses"], a["adjacent"]):
        ok, wmin = beam_feasible(float(m), float(L), budget)
        if not ok:
            bad.append(dict(name=str(name), mass=float(m), length=float(L), w_min=wmin, w_max=float(budget.beam(m))))
    return bad


def summarise(d, budget):
    refs = {Path(f).stem.split("voyager-")[1]: np.load(f) for f in glob.glob(f"{d}/voyager-*.npz")}
    ref_meta = {
        Path(f).stem.split("voyager-")[1]: json.loads(Path(f).read_text()) for f in glob.glob(f"{d}/voyager-*.json")
    }
    out = []
    for f in sorted(glob.glob(f"{d}/*.json")):
        if Path(f).stem.startswith("voyager-") or not Path(f[:-5] + ".npz").exists():
            continue
        meta = json.loads(Path(f).read_text())
        a = np.load(f[:-5] + ".npz")
        band = meta["band"] or "broadband"
        r = refs[band]
        comp_ref = np.asarray(ref_meta[band]["target"])
        row = dict(
            id=meta["id"],
            group=meta["group"],
            band=band,
            topology_seed=meta["topology_seed"],
            stored=meta["stored"],
            plain=meta["plain"],
            scenarios={},
            bins={},
            ref_vs_comp={},
        )
        for name, (v, eta, groups) in SCENARIOS.items():
            s, parts = curves(a, v, eta, groups, budget)
            sr, _ = curves(r, v, eta, groups, budget)
            ratio = np.log10(s / sr)
            row["scenarios"][name] = float(np.mean(ratio))
            row["ref_vs_comp"][name] = float(np.mean(np.log10(sr / comp_ref)))
            if name in ("a_competition", "b_realistic_optics", "c_full"):
                fr = a["freqs"]
                row["bins"][name] = {
                    f"{lo}-{hi}": float(np.mean(ratio[(fr >= lo) & (fr < hi)]))
                    for lo, hi in FBINS
                    if np.any((fr >= lo) & (fr < hi))
                }
            if name == "c_full":
                row["share_c"] = {k: float(np.mean(v**2 / s**2)) for k, v in parts.items()}
                row["vs_comp_ref_c"] = float(np.mean(np.log10(s / comp_ref)))
        row["dominant_optics"] = dominant_optics(a, budget)
        row["beam_infeasible"] = beam_check(a, budget)
        out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = summarise(a.dir, Budget())
    Path(a.out).write_text(json.dumps(rows, indent=1))
    for r in rows:
        s = r["scenarios"]
        print(
            f"{r['id']:<28} {r['band']:<12} a {s['a_competition']:+.3f} b {s['b_realistic_optics']:+.3f} "
            f"c {s['c_full']:+.3f} | L {s['loss30ppm']:+.3f} eta {s['eta90']:+.3f} inj {s['inj10']:+.3f} "
            f"susp {s['b+suspension']:+.3f} coat {s['b+coating']:+.3f} seis {s['b+seismic_nn']:+.3f}"
        )


if __name__ == "__main__":
    main()
