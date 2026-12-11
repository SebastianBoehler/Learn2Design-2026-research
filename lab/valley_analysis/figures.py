"""Figures for docs/research/2026-12-12-valley-mechanism-and-next.md from the i075 pilot logs and replays.

  .venv/bin/python -m lab.valley_analysis.figures --raw RAW_DIR --analysis ANALYSIS_DIR
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#1f1f1f", "#8a8a8a"
ARMS = {"b150": ("VALLEY", "difo", BLUE, "-"), "b151": ("VALLEY", "reference", BLUE, ":"),
        "b152": ("Adam", "difo", ORANGE, "-"), "b153": ("Adam", "reference", ORANGE, ":")}
GRID = np.unique(np.round(np.logspace(0, math.log10(150000), 120)).astype(int))


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(True, color="#e6e6e6", lw=.6)
    ax.tick_params(colors=INK, labelsize=8)


def lane_best_curves(run):
    lanes = {}
    path = run / "queries.jsonl.gz"
    with gzip.open(path, "rt") as handle:
        for line in handle:
            r = json.loads(line)
            if not r["scored"]:
                continue
            v = r["sensitivity"] if r["feasible"] and r["sensitivity"] is not None else math.inf
            lanes.setdefault(r["lane"], ([], []))
            lanes[r["lane"]][0].append(r["lane_queries"]); lanes[r["lane"]][1].append(v)
    curves = []
    for n, v in lanes.values():
        n, v = np.asarray(n), np.minimum.accumulate(np.asarray(v))
        idx = np.searchsorted(n, GRID, side="right") - 1
        curve = np.where(idx >= 0, v[np.clip(idx, 0, None)], math.inf)
        curve[GRID > n[-1]] = np.nan  # lane paused or run ended
        curves.append(curve)
    return np.asarray(curves)


def figure_depth(raw, out):
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.1), sharey=True)
    for ax, stat, title in ((axes[0], "median", "Median lane"), (axes[1], "min", "Best lane")):
        for batch, (step, core, color, ls) in ARMS.items():
            for k, run in enumerate(sorted(raw.glob(f"{batch}-i075-screen-fer/r3-c*-s1"))):
                c = lane_best_curves(run)
                c = np.where(np.isfinite(c), c, np.nan)
                with np.errstate(all="ignore"):
                    y = np.nanmedian(c, 0) if stat == "median" else np.nanmin(c, 0)
                ax.plot(GRID, y, color=color, ls=ls, lw=1.4, alpha=.9,
                        label=f"{step} / {core}" if k == 0 else None)
        ax.set_xscale("log"); ax.set_title(title, fontsize=9, color=INK, loc="left"); style(ax)
        ax.set_xlabel("queries per lane", fontsize=8); ax.axhline(0, color=MUTED, lw=.6)
    axes[0].set_ylabel("best feasible loss so far", fontsize=8); axes[0].set_ylim(-1, 6)
    axes[1].legend(fontsize=7, frameon=False, loc="upper right")
    fig.text(.01, .005, "i075 pilot, r3-c1..c3, 48 lanes, halving 500/1k/2k/4k. VALLEY runs stop at 500-1,000 queries per lane (DLAED4 crash, since fixed).",
             fontsize=6.5, color=MUTED)
    fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(out, dpi=160); plt.close(fig)


def figure_steps(logs, out):
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.9))
    for r in logs:
        batch = Path(r["run"]).parent.name[:4]
        step, core, color, ls = ARMS[batch]
        mid = [math.sqrt(max(b["lane_queries"][0], 1) * min(b["lane_queries"][1], 150000)) for b in r["per_bin"]]
        lab = f"{step} / {core}" if r["run"].endswith("c1-s1") else None
        axes[0].plot(mid, [b["improving_mean"] for b in r["per_bin"]], color=color, ls=ls, lw=1.3, marker="o", ms=3, label=lab)
        axes[1].plot(mid, [b["infeasible_mean"] for b in r["per_bin"]], color=color, ls=ls, lw=1.3, marker="o", ms=3)
        axes[2].plot(mid, [b["penalty_when_infeasible_q50_90"][0] for b in r["per_bin"]], color=color, ls=ls, lw=1.3, marker="o", ms=3)
    titles = ("Trials setting a new lane record", "Trials over a power limit", "Median penalty of those trials")
    for ax, t in zip(axes, titles):
        ax.set_xscale("log"); style(ax); ax.set_title(t, fontsize=8.5, loc="left", color=INK)
        ax.set_xlabel("queries per lane (bin centre)", fontsize=8)
    axes[2].set_yscale("log"); axes[0].legend(fontsize=6.5, frameon=False)
    fig.tight_layout(); fig.savefig(out, dpi=160); plt.close(fig)


def figure_curvature(valley, adam, out):
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.9))
    for k, trace in valley["traces"].items():
        t = [x for x in trace if x["kind"] == "trial"]
        n = np.asarray([x["n"] for x in t])
        w = 25
        smooth = lambda v: np.convolve(v, np.ones(w) / w, mode="valid")  # noqa: E731
        axes[0].plot(n[w - 1:], smooth(np.asarray([x["neg_decrease_share"] for x in t])), color=BLUE, lw=1, alpha=.8)
        axes[1].plot(n, [x["step"] for x in t], color=BLUE, lw=.6, alpha=.6,
                     label="VALLEY step" if k == str(valley["lanes"][0]) else None)
    for k, trace in adam["traces"].items():
        t = [x for x in trace if x["kind"] == "trial"]
        axes[1].plot([x["n"] for x in t], [x["step"] for x in t], color=ORANGE, lw=.6, alpha=.6,
                     label="Adam step" if k == str(adam["lanes"][0]) else None)
    for name, rep, color in (("VALLEY", valley, BLUE), ("Adam", adam, ORANGE)):
        for e in rep["endpoints"].values():
            lam = np.abs(np.asarray(e["hessian_h1e-06"]["top10"]))
            axes[2].plot(range(1, 11), lam, color=color, lw=1, marker="o", ms=2.5, alpha=.8)
        axes[2].plot([], [], color=color, label=f"{name} endpoints")
    axes[0].set_title("Decrease share from negative curvature", fontsize=8.5, loc="left")
    axes[1].set_title("Step length in chart y", fontsize=8.5, loc="left"); axes[1].set_yscale("log")
    axes[2].set_title("Largest |Hessian eigenvalues| at endpoint", fontsize=8.5, loc="left"); axes[2].set_yscale("log")
    axes[0].set_xlabel("queries per lane", fontsize=8); axes[1].set_xlabel("queries per lane", fontsize=8)
    axes[2].set_xlabel("eigenvalue rank", fontsize=8)
    for ax in axes:
        style(ax)
    axes[1].legend(fontsize=6.5, frameon=False); axes[2].legend(fontsize=6.5, frameon=False)
    fig.text(.01, .005, "CPU replay of r3-c1 lanes 24, 42, 15, 0 (difo 0.2.0); 25-trial moving mean in the left panel.",
             fontsize=6.5, color=MUTED)
    fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(out, dpi=160); plt.close(fig)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--raw", type=Path, required=True)
    p.add_argument("--analysis", type=Path, required=True)
    a = p.parse_args(argv)
    logs = json.loads((a.analysis / "pilot-logs.json").read_text())
    figure_depth(a.raw, a.analysis / "fig1-depth-vs-queries.png")
    figure_steps(logs, a.analysis / "fig2-records-and-power.png")
    v, d = a.analysis / "replay-valley-r3c1.json", a.analysis / "replay-adam-r3c1.json"
    if v.exists() and d.exists():
        figure_curvature(json.loads(v.read_text()), json.loads(d.read_text()), a.analysis / "fig3-curvature.png")


if __name__ == "__main__":
    main()
