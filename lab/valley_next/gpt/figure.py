"""Measured cumulative first passages and lane funding on the two paired panels."""
import json

import matplotlib.pyplot as plt
import numpy as np

from lab.valley_next.gpt.passages import OUT, PANELS

Q = np.array([250, 500, 1000, 2000, 4000, 8000, 16000, 32000])
LABELS = ["250", "500", "1k", "2k", "4k", "8k", "16k", "32k"]
INK = "#203245"
COLORS = ("#b04b21", "#006e83")


def panel(axes, runs, title):
    axes[0].set_title(title, fontsize=12, weight="bold", color=INK, loc="left", pad=12)
    for i, label in enumerate(["Uniform", "Donors"]):
        arm = runs[i::2]
        n = sum(row["starts"] for row in arm)
        first = np.array([v[1:] for row in arm for v in row["first"]], dtype=float)
        for j, ax in enumerate(axes[:3]):
            hits = np.sort(first[np.isfinite(first[:, j]) & (first[:, j] <= Q[-1]), j])
            x = np.r_[1, hits, Q[-1]]
            y = np.r_[0, np.arange(1, len(hits) + 1), len(hits)] * 100 / n
            ax.step(x, y, where="post", lw=2, color=COLORS[i], ls=("--", "-")[i])
            ax.text(36000, y[-1], f"{y[-1]:.1f}%", color=COLORS[i], fontsize=9, va="center")
        counts = [sum(row["snapshots"][str(q)]["funded"] for row in arm) for q in Q]
        axes[3].text(170, .45 - .36*i, label, color=COLORS[i], fontsize=9, ha="right")
        for q, count in zip(Q, counts):
            axes[3].text(q, .45 - .36*i, str(count), ha="center", color=COLORS[i], fontsize=9)

    for ax, top in zip(axes[:3], [40, 20, 3]):
        ax.set_ylim(-.07*top, 1.06*top)
        ax.set_yticks([0, top/2, top], ["0", f"{top/2:g}%", f"{top}%"])
        ax.grid(axis="y", color="#dce4ea", lw=.8)
        ax.set_axisbelow(True)
        ax.set_xticks([])
    for ax in axes:
        ax.set_xscale("log", base=2)
        ax.set_xlim(215, 53500)
        ax.spines[:].set_visible(False)
        ax.tick_params(which="both", length=0, labelsize=9, colors=INK)
        ax.tick_params(axis="x", labelbottom=False)
    axes[3].axis("off")
    for q, label in zip(Q, LABELS):
        axes[3].text(q, .86, label, ha="center", color=INK, weight="bold", fontsize=9)


def main():
    fig, grid = plt.subplots(4, 2, figsize=(10, 6), height_ratios=[1, 1, 1, .6])
    fig.subplots_adjust(left=.12, right=.97, top=.86, bottom=.14, wspace=.28, hspace=.23)
    titles = ["Round 4    ·    384 starts per arm", "Harvest    ·    960 uniform, 240 donors"]
    for i, name in enumerate(PANELS):
        panel(grid[:, i], json.loads((OUT / f"{name}.json").read_bytes())["runs"], titles[i])
    for ax, text in zip(grid[:, 0], ["< 0", "< −0.5", "< −0.9"]):
        ax.set_ylabel(text, color=INK, fontsize=11, rotation=0, ha="right", va="center", labelpad=10)
    fig.text(.017, .951, "Measured share of all starts reaching a feasible loss below each threshold",
             color=INK, fontsize=13, weight="bold")
    fig.text(.017, .067, "Bottom rows show funded lanes at each query count. Hits persist after a lane is paused.",
             fontsize=10, color=INK)
    fig.text(.017, .028, "Round 4 cases 1–2 and harvest cases 1–5. Curves show cumulative hits through 32k scored queries per lane.",
             fontsize=9, color=INK)
    fig.savefig(OUT / "passages.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
