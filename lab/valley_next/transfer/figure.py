"""Figure for the transferable global-search note: the staircase, the radius cut and inherited levels.

  .venv/bin/python -m lab.valley_next.transfer.figure --cache CACHE --data DATA_DIR UNIFORM_RUN DONOR_RUN
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from lab.valley_next.fable.cache import RunLog
from lab.valley_next.transfer.staircase import best_curve

ACCENT, DARK, GREY = "#A51E37", "#333333", "#9A9A9A"


def panel_stairs(ax, uniform, donor, cache):
    for run, color, label in ((donor, GREY, "donor starts"), (uniform, ACCENT, "uniform starts")):
        log = RunLog(run, cache)
        first = True
        for k in sorted(log.bounds):
            lane = log.lane(k)
            if lane["n"][-1] < 8000:
                continue
            best = best_curve(lane)
            keep = np.unique(np.geomspace(1, len(best), 400).astype(int)) - 1
            ax.plot(lane["n"][keep], best[keep], color=color, lw=.7, alpha=.8, label=label if first else None)
            first = False
    for y in (0.4, 0.1):
        ax.axhline(y, color=DARK, lw=.5, ls=":")
    ax.set_xscale("log")
    ax.set_xlim(200, 2e5)
    ax.set_ylim(-1.05, 1.2)
    ax.set_xlabel("queries of the lane")
    ax.set_ylabel("best feasible loss of the lane")
    ax.set_title("a  Lanes funded past 8,000 queries, one topology", loc="left", fontsize=9)
    ax.legend(frameon=False, fontsize=7, loc="upper right")


def panel_hazard(ax, pooled):
    labels = ["<1e-5", "1e-5\n–1e-4", "1e-4\n–1e-3", "1e-3\n–1e-2", "≥1e-2"]
    x = np.arange(len(labels))
    for offset, kind, color in ((-.2, "uniform", ACCENT), (.2, "donors", GREY)):
        rows = pooled[kind]["hazard"]
        share = [100 * r["share_gaining"]["0.02"] for r in rows]
        ax.bar(x + offset, share, .38, color=color, label=f"{kind.rstrip('s')} starts")
        for xi, r, s in zip(x + offset, rows, share):
            ax.text(xi, s + .6, str(r["windows"]), ha="center", fontsize=6, color=DARK)
    ax.set_xticks(x, labels, fontsize=7)
    ax.set_xlabel("median trust radius in the previous 2,000 queries")
    ax.set_ylabel("windows gaining ≥ 0.02 (%)")
    ax.set_title("b  Only lanes with a live radius still step", loc="left", fontsize=9)
    ax.text(0.02, .9, "numbers: windows of 2,000 queries", transform=ax.transAxes, fontsize=6.5, color=DARK)
    ax.legend(frameon=False, fontsize=7, loc="center left")


def panel_heritage(ax, pooled):
    names = [("shelf 0.4", "+0.25…+0.5"), ("shelf 0.1", "+0.05…+0.25"), ("low", "−0.3…+0.05")]
    rows = pooled["uniform"]["heritage"]
    x = np.arange(len(names))
    for offset, key, color, label in ((-.2, "ends_below_0", ACCENT, "ends below 0"),
                                      (.2, "ends_below_-0.3", DARK, "ends below −0.3")):
        share = [100 * rows[n][key] / rows[n]["lanes"] for n, _ in names]
        ax.bar(x + offset, share, .38, color=color, label=label)
        for xi, (n, _), s in zip(x + offset, names, share):
            ax.text(xi, s + 1.5, f"{rows[n][key]}/{rows[n]['lanes']}", ha="center", fontsize=6.5, color=DARK)
    ax.set_xticks(x, [label for _, label in names], fontsize=7)
    ax.set_xlabel("best feasible loss at 4,000 queries")
    ax.set_ylabel("lanes funded to 16,000 queries (%)")
    ax.set_title("c  The level reached early is inherited", loc="left", fontsize=9)
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7, loc="upper left")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("uniform", type=Path)
    p.add_argument("donor", type=Path)
    a = p.parse_args(argv)
    pooled = json.loads((a.data / "staircase.json").read_text())["pooled"]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.4))
    panel_stairs(axes[0], a.uniform, a.donor, a.cache)
    panel_hazard(axes[1], pooled)
    panel_heritage(axes[2], pooled)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(a.data / "fig-staircase.png", dpi=170)


if __name__ == "__main__":
    main()
