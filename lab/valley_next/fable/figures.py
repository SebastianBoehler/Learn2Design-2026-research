"""Figure for the Dec 12 VALLEY theory note, from the JSON outputs of this package.

  .venv/bin/python -m lab.valley_next.fable.figures --data DATA_DIR
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ACCENT, DARK, GREY = "#A51E37", "#333333", "#9A9A9A"


def panel_rank(ax, stats):
    for batch, color, label in (("b165-i075-r4-fer", ACCENT, "192 lanes, final at ~20k queries"),
                                ("b164-i075-r4-fer", DARK, "48 lanes, final at ~95k queries")):
        checks = stats[batch]["summary"]["checks"]
        ax.plot([c["queries"] for c in checks], [c["spearman_mean"] for c in checks], "o-", color=color, label=label, ms=4)
    for q in (500, 1000, 2000, 4000):
        ax.axvline(q, color=GREY, lw=.6, ls=":")
    ax.set_xscale("log")
    ax.set_xlabel("queries per lane at ranking time")
    ax.set_ylabel("rank correlation with final best")
    ax.set_title("a  Early ranks carry little information", loc="left", fontsize=9)
    ax.text(520, .02, "stock rungs", color=GREY, fontsize=7)
    ax.legend(frameon=False, fontsize=7, loc="upper left")
    ax.set_ylim(0, 1)


def panel_stall(ax, stats, boundary):
    runs = stats["b158-i075-r4-fer"]["runs"]
    bins = {}
    for r in runs:
        for b in r["regime_finalists"]:
            if b["gain_in_bin_mean"] is not None:
                bins.setdefault(b["lane_queries"][0], []).append((b["gain_in_bin_mean"], 1 - b["accepted"]))
    xs = sorted(k for k in bins if k >= 2000)
    gain = [np.mean([v[0] for v in bins[k]]) for k in xs]
    ax.plot(xs, gain, "o-", color=ACCENT, ms=4)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("finalist queries (start of bin; bins double)")
    ax.set_ylabel("gain in best feasible loss within bin", color=ACCENT)
    twin = ax.twinx()
    twin.plot(xs, [np.mean([v[1] for v in bins[k]]) for k in xs], "s--", color=DARK, ms=3)
    twin.set_ylim(0, 1)
    twin.set_ylabel("rejected share of trials", color=DARK)
    ax.set_title("b  Finalists stop paying after ~30k queries", loc="left", fontsize=9)


def panel_width(ax, stats):
    runs = stats["b165-i075-r4-fer"]["runs"]
    ks = [1, 2, 4, 8, 16, 32, 64]
    mean = [np.mean([r["selection"]["endpoints"]["expected_best_of_k"][str(k)] for r in runs]) for k in ks]
    ax.plot(ks, mean, "o-", color=ACCENT, ms=4, label="best of k random finished lanes (b165)")
    ax.plot([96], [np.mean([r["selection"]["endpoints"]["best"] for r in runs])], "o", color=ACCENT, ms=4)
    slope = (mean[-1] - mean[-3]) / 2
    ax.plot([16, 512], [mean[4], mean[4] + slope * 5], ":", color=GREY, label=f"{slope:+.3f} per doubling")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("lanes run to ~20k queries, k")
    ax.set_ylabel("expected best feasible loss")
    ax.set_title("c  Width is an order statistic", loc="left", fontsize=9)
    ax.legend(frameon=False, fontsize=7)


def panel_kkt(ax, kkt):
    decades = [-6, -3, 0, 3, 6, 9]
    for row in kkt:
        share = [row["eig_decades"][f"1e{e}"] / row["dimension"] for e in decades]
        ax.plot(decades, share, "-", color=GREY, lw=.8)
    mean = [np.mean([row["eig_decades"][f"1e{e}"] / row["dimension"] for row in kkt]) for e in decades]
    ax.plot(decades, mean, "o-", color=ACCENT, ms=4)
    ax.set_xlabel("log10 of curvature magnitude")
    ax.set_ylabel("share of eigenvalues above")
    ax.set_title("d  Curvature at the 4-h bests spans >15 decades", loc="left", fontsize=9)
    ports = np.mean([row["ports_within"]["1e-6"] for row in kkt])
    rank = np.mean([row["active_rank"] for row in kkt])
    ax.text(.38, .86, f"ports within 1e-6 of a power limit: {ports:.0f} on average\n(independent: {rank:.0f})",
            transform=ax.transAxes, fontsize=7, color=DARK)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--data", type=Path, required=True)
    a = p.parse_args(argv)
    stats = json.loads((a.data / "lanestats.json").read_text())
    boundary = json.loads((a.data / "boundary.json").read_text())
    kkt = json.loads((a.data / "kkt-b158-bests.json").read_text())
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False})
    fig, axes = plt.subplots(2, 2, figsize=(9, 6.2))
    panel_rank(axes[0, 0], stats)
    panel_stall(axes[0, 1], stats, boundary)
    panel_width(axes[1, 0], stats)
    panel_kkt(axes[1, 1], kkt)
    fig.tight_layout()
    fig.savefig(a.data / "fig-valley-theory.png", dpi=170)
    print(a.data / "fig-valley-theory.png")


if __name__ == "__main__":
    main()
