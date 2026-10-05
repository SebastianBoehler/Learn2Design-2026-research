"""Plot independently reconstructed historical contrasts; no Objective calls."""

from __future__ import annotations

import json
from pathlib import Path
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "run_data/review-20260930/evolution"
BLUE, ORANGE, GRAY = "#17648e", "#bd4e25", "#58636d"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "savefig.dpi": 180})


def save(fig, name: str) -> None:
    for suffix in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"{name}.{suffix}", bbox_inches="tight")
    plt.close(fig)


def paired_gains(data: dict) -> None:
    early = data["early"]["exp051_summary"]["topology_deltas"]
    panels = [
        ("Our archive-reset policy", "EXP051 · 10 development pairs · 20 min",
         list(early), list(early.values())),
        ("Complete public recipe", "EXP092–095 · 6 development pairs · 4 h",
         [str(p["topology"]) for p in data["public_reference"]],
         [p["delta"] for p in data["public_reference"]]),
        ("Our mixed correction clocks", "EXP109 · 2 development pairs · 4 h",
         [str(p["topology"]) for p in data["mixed_age"]],
         [p["delta"] for p in data["mixed_age"]]),
        ("Whole derivative versus old policy", "EXP112 · 2 fresh development pairs · 4 h",
         [str(p["topology"]) for p in data["old_submission"]],
         [p["delta"] for p in data["old_submission"]]),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for ax, (title, subtitle, labels, values) in zip(axes.flat, panels):
        y = np.arange(len(values))
        ax.axvline(0, color=GRAY, linewidth=0.9)
        ax.hlines(y, 0, values, colors=[BLUE if v < 0 else ORANGE for v in values], linewidth=2)
        ax.scatter(values, y, color=[BLUE if v < 0 else ORANGE for v in values], s=34, zorder=3)
        mean = statistics.mean(values)
        ax.axvline(mean, color=BLUE, linestyle="--", linewidth=1.2)
        ax.set_yticks(y, labels)
        ax.invert_yaxis()
        ax.set_title(title, loc="left", fontsize=12, pad=20)
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, color=GRAY, fontsize=9)
        ax.set_xlabel(f"Candidate − comparator loss · mean {mean:+.6f}")
        ax.grid(axis="x", alpha=0.16)
    fig.suptitle("Measured gains came from distinct interventions and distinct panels", x=0.04, ha="left", fontsize=15)
    fig.text(0.04, 0.01, "Negative is better. Panel-specific scales; effects cannot be added across cohorts.\n"
             "Public recipe gain is attributed external work. Mixed clocks isolate a narrower intervention; no broad repeatability claim.",
             fontsize=9, color=GRAY)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    save(fig, "paired-breakthroughs")


def horizon(data: dict) -> None:
    fig, axes = plt.subplots(2, 4, figsize=(13, 6), sharex=True)
    pairs = data["prefix_reversals"]
    for ax, pair in zip(axes.flat, pairs):
        values = [pair["deltas"][str(t)] for t in (3600, 7200, 10800, 14400)]
        ax.axhline(0, color=GRAY, linewidth=0.9)
        ax.plot([1, 2, 3, 4], values, "o-", color=BLUE, linewidth=1.8)
        ax.set_title(f"{pair['experiment'].upper()} / {pair['topology']}", loc="left", fontsize=11)
        ax.grid(alpha=0.16)
    for ax, pair in zip(axes.flat[6:], data["mixed_age"]):
        arms = pair["arms"]
        values = [arms["rank4_mixed_age"]["cutoffs"][str(t)] -
                  arms["rank4"]["cutoffs"][str(t)] for t in (3600, 7200, 10800, 14400)]
        ax.axhline(0, color=GRAY, linewidth=0.9)
        ax.plot([1, 2, 3, 4], values, "o-", color=BLUE, linewidth=1.8)
        ax.set_title(f"EXP109 / {pair['topology']}", loc="left", fontsize=11)
        ax.grid(alpha=0.16)
    for ax in axes[1]:
        ax.set_xlabel("Scored hours")
    for ax in axes[:, 0]:
        ax.set_ylabel("Candidate − native loss")
    fig.suptitle("Early quality and four-hour quality repeatedly gave different answers", x=0.04, ha="left", fontsize=15)
    fig.text(0.04, 0.01, "Exact feasible minima reconstructed at each cutoff; each panel has its own y scale.\n"
             "Selected development cases, not a calibrated early-stopping rule. EXP109 wins emerge after one-hour harm.", color=GRAY, fontsize=9)
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    save(fig, "horizon-reversals")


def context() -> None:
    rows = json.loads((OUT / "git-footprint.json").read_text())
    rows = [rows[1], rows[2], rows[4], rows[5]]
    labels = ["Sep22\nbefore cleanup", "Sep22\nafter cleanup", "Sep26\nGit HEAD", "Sep30\nworking tree"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    bottom = np.zeros(4)
    for field, color in zip(("AGENTS.md", "STATUS.md", "docs/agents/research-approach.md"),
                            (BLUE, ORANGE, GRAY)):
        values = [r[field] for r in rows]
        axes[0].bar(labels, values, bottom=bottom, color=color, label=field)
        bottom += values
    axes[0].set_ylabel("Lines in active authority entry points")
    axes[0].set_title("Historical context was removed, then regrew", loc="left")
    axes[0].legend(fontsize=8)
    axes[1].bar(labels, [r["lab_python_files"] for r in rows], color=BLUE)
    axes[1].set_ylabel("Python files in lab, including tests")
    axes[1].set_title("Campaign implementations accumulated", loc="left")
    fig.text(0.04, 0.01, "Counts describe footprint, not defects or proof of unnecessary code. Many small files serve modularity and frozen evidence.\n"
             "Git checkpoints and current working tree differ; repository evolution is not captured by Git alone.", fontsize=9, color=GRAY)
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    save(fig, "context-and-campaign-growth")


def main() -> None:
    data = json.loads((OUT / "evidence.json").read_text())
    paired_gains(data)
    horizon(data)
    context()


if __name__ == "__main__":
    main()
