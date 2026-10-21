"""Figures for the realistic-noise note (Oct 21): Voyager cross-check, spectra, scenario waterfall.

    PYTHONPATH=. .venv/bin/python -m lab.realistic_noise.figures --dir DIR --summary DIR/summary.json --out FIGDIR

differometor's strain unit puts +h on horizontal and -h on vertical spaces, so a Michelson DARM is 2 h L:
one test mass moved by x reads as h = x / (2 L) here and x / L in pygwinc. Curves from pygwinc are
divided by 2 for the comparison.
"""
from __future__ import annotations

import argparse, json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from lab.realistic_noise.analyse import SCENARIOS, curves
from lab.realistic_noise.budget import GROUPS, Budget

COL = dict(quantum="#3b6fb6", laser="#999999", coating="#c4512b", substrate="#e3a33b", suspension="#6a3d9a",
           seismic="#2f8f5b", newtonian="#7fb77e")


def voyager_crosscheck(d, budget, out):
    r = np.load(Path(d) / "voyager-broadband.npz")
    f = r["freqs"]
    g = budget.d
    gf = np.asarray(g["freq"])
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.loglog(gf, np.asarray(g["strain"]["total"]) / 2, "k", lw=2, label="pygwinc Voyager total / 2")
    ax.loglog(gf, np.asarray(g["strain"]["quantum"]) / 2, "k--", label="pygwinc quantum / 2")
    ax.loglog(gf, np.asarray(g["strain"]["classical"]) / 2, "k:", label="pygwinc classical / 2")
    for name, ls in (("a_competition", "-"), ("b_realistic_optics", "--"), ("c_full", "-")):
        v, eta, grp = SCENARIOS[name]
        s, parts = curves(r, v, eta, grp, budget)
        ax.loglog(f, s, ls, lw=1.6, label=f"differometor Voyager, {name}")
    _, parts = curves(r, "real", 0.9, GROUPS, budget)
    cl = np.sqrt(sum(parts[k] ** 2 for k in GROUPS))
    ax.loglog(f, cl, ":", color="#c4512b", label="differometor Voyager, classical part")
    ax.set(xlabel="frequency [Hz]", ylabel="strain ASD (differometor units) [1/rtHz]", xlim=(4, 5000))
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(out / "voyager-crosscheck.png", dpi=150)
    plt.close(fig)


def spectra(d, design, budget, out):
    a = np.load(Path(d) / f"{design}.npz")
    meta = json.loads((Path(d) / f"{design}.json").read_text())
    r = np.load(Path(d) / f"voyager-{meta['band'] or 'broadband'}.npz")
    f = a["freqs"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, name in zip(axs, ("a_competition", "c_full")):
        v, eta, grp = SCENARIOS[name]
        s, parts = curves(a, v, eta, grp, budget)
        sr, _ = curves(r, v, eta, grp, budget)
        ax.loglog(f, sr, "k--", lw=1.5, label="Voyager (same assumptions)")
        ax.loglog(f, s, "k", lw=2, label="design total")
        for k, p in parts.items():
            ax.loglog(f, p, color=COL[k], lw=1, label=k)
        ax.set(title=f"{design}: {name}", xlabel="frequency [Hz]")
        ax.grid(alpha=0.3, which="both")
    axs[0].set_ylabel("strain ASD (differometor units)")
    axs[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / f"spectra-{design}.png", dpi=150)
    plt.close(fig)


def waterfall(rows, out):
    order = ["a_competition", "loss30ppm", "eta90", "inj10", "b_realistic_optics", "b+coating",
             "b+suspension", "b+seismic_nn", "c_full"]
    groups = sorted({r["group"] for r in rows})
    fig, ax = plt.subplots(figsize=(10, 4.2))
    w = 0.8 / len(groups)
    for i, g in enumerate(groups):
        vals = np.array([[r["scenarios"][s] for s in order] for r in rows if r["group"] == g])
        ax.bar(np.arange(len(order)) + i * w, np.median(vals, 0), w, label=f"{g} (n={len(vals)}, median)")
        ax.plot(np.arange(len(order)) + i * w, vals.T, ".", color="k", ms=2)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(np.arange(len(order)) + 0.4 - w / 2, order, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("loss vs Voyager under the same assumptions")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "scenario-waterfall.png", dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--designs", nargs="*", default=[])
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    b = Budget()
    rows = json.loads(Path(a.summary).read_text())
    voyager_crosscheck(a.dir, b, out)
    waterfall(rows, out)
    for dsg in a.designs or [min(rows, key=lambda r: r["scenarios"]["a_competition"])["id"]]:
        spectra(a.dir, dsg, b, out)


if __name__ == "__main__":
    main()
