"""Rebuild PNG/PDF figures: .venv/bin/python research_artifact/tools/round1_comparison/plots.py"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from data import (
    OUT,
    COLORS,
    LABELS,
    HIGHLIGHT,
    leader,
    names,
    loss,
    curve,
    minutes,
    within_rank,
    checkpoints,
    number,
    validate,
    development,
)
import numpy as np

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.labelcolor": "#334155",
        "text.color": "#172b40",
        "axes.edgecolor": "#cad1db",
        "figure.facecolor": "#fafbfc",
        "axes.facecolor": "#fafbfc",
        "savefig.facecolor": "#fafbfc",
    }
)
validate()
pdf = PdfPages(OUT / "comparison.pdf")


def save(fig, name, note):
    fig.text(0.02, 0.012, note, fontsize=8, color="#526174")
    fig.savefig(OUT / (name + ".png"), dpi=180, bbox_inches="tight")
    fig.savefig(OUT / (name + ".svg"), bbox_inches="tight")
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def style(ax):
    ax.grid(axis="y", alpha=0.18)
    ax.set_axisbelow(True)


# A compact entry point, with full-field context and focused comparisons.
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.subplots_adjust(hspace=0.36, wspace=0.27, bottom=0.09, top=0.89)
fig.suptitle("Round 1: where the performance gap comes from", fontsize=22, x=0.07, ha="left")
fig.text(
    0.07,
    0.915,
    "Official results · 43 participants · 10 shared topologies · lower feasible loss is better",
    fontsize=12,
)
ax = axes[0, 0]
chosen = list(range(10)) + [30]
for y, i in enumerate(chosen):
    c = COLORS.get(names[i], "#99a9b9")
    ax.errorbar(loss[i].mean(), y, xerr=number(leader[i], "score_sem"), fmt="o", color=c, capsize=3)
ax.set_yticks(range(11), [f"#{i + 1}  {names[i]}" for i in chosen])
ax.invert_yaxis()
ax.set_xlabel("Mean final loss ± 1 SEM across ten topologies")
ax.set_title("The top ten and our old submission", loc="left")
ax.grid(axis="x", alpha=0.18)
ax = axes[0, 1]
for n in ["jagarwal", "bohanlyu", "s_boehler"]:
    ax.plot(minutes, curve[n], "-o", color=COLORS[n], label=LABELS[n], lw=2.5, ms=4)
ax.set_title("How the gap evolves during four hours", loc="left")
ax.set_xlabel("Scored minutes")
ax.set_ylabel("Mean best feasible loss")
ax.legend(fontsize=8)
ax.set_xticks(minutes)
style(ax)
ax = axes[1, 0]
for n, offset in [("jagarwal", -0.24), ("bohanlyu", 0), ("s_boehler", 0.24)]:
    ax.bar(np.arange(1, 11) + offset, loss[names.index(n)], width=0.23, color=COLORS[n], label=LABELS[n])
ax.set_xticks(range(1, 11))
ax.set_xlabel("Shared official run / topology")
ax.set_ylabel("Final feasible loss")
ax.set_title("One very poor run, plus a broad deficit", loc="left")
style(ax)
ax = axes[1, 1]
ax.scatter(
    [number(r, "mean_evaluation_count") / 1000 for r in leader], loss.mean(axis=1), color="#a7b2c0", s=30, alpha=0.6
)
for n in HIGHLIGHT:
    i = names.index(n)
    x = number(leader[i], "mean_evaluation_count") / 1000
    ax.scatter(x, loss[i].mean(), color=COLORS[n], s=65, zorder=4)
    ax.annotate(
        f"#{i + 1} {n}",
        (x, loss[i].mean()),
        xytext=(5, {0: 8, 1: 25, 2: 7, 3: 42, 30: 7}.get(i, 7)),
        textcoords="offset points",
        fontsize=8,
        color=COLORS[n],
    )
ax.set_ylim(-0.12, 5.8)
ax.set_xlim(0, 195)
ax.set_xlabel("Mean evaluations per four-hour run (thousands)")
ax.set_ylabel("Mean final loss")
ax.set_title("More evaluations alone do not explain quality", loc="left")
style(ax)
save(
    fig,
    "01-overview",
    "Checkpoints before 240 minutes can be sampled upper bounds; lines join reported samples, not continuous logs. New submission 213 has no official score yet.",
)

# Every participant and all ten final run scores, with no clipping or log transform.
fig, (a, b) = plt.subplots(1, 2, figsize=(16, 16), gridspec_kw={"width_ratios": [1, 1.5]})
fig.subplots_adjust(left=0.17, right=0.95, bottom=0.07, top=0.92, wspace=0.10)
fig.suptitle("Every submission, on every shared topology", fontsize=23, x=0.17, ha="left")
fig.text(
    0.17,
    0.94,
    "Rows follow official mean-score rank. Cell text is final loss; color is rank within that topology.",
    fontsize=11,
)
ys = np.arange(43)
for i, n in enumerate(names):
    a.errorbar(
        loss[i].mean(), i, xerr=number(leader[i], "score_sem"), fmt="o", color=COLORS.get(n, "#95a4b4"), capsize=2, ms=4
    )
a.set_yticks(ys, [f"#{i + 1:02}  {n}" for i, n in enumerate(names)], fontsize=9)
a.set_ylim(42.6, -0.6)
a.set_xlabel("Mean final loss ± 1 SEM")
a.grid(axis="x", alpha=0.2)
a.set_title("Official aggregate score", loc="left")
im = b.imshow(within_rank, cmap="cividis_r", vmin=1, vmax=43, aspect="auto")
for i in range(43):
    for j in range(10):
        b.text(
            j,
            i,
            f"{loss[i, j]:.2f}",
            ha="center",
            va="center",
            fontsize=7,
            color="white" if within_rank[i, j] > 23 else "#172b40",
        )
b.set_xticks(range(10), range(1, 11))
b.set_yticks([])
b.set_xlabel("Shared official run / topology")
b.set_title("430 final losses", loc="left")
for i in [0, 3, 30]:
    a.axhspan(i - 0.45, i + 0.45, color=COLORS[names[i]], alpha=0.08)
    for edge in [i - 0.5, i + 0.5]:
        b.axhline(edge, color=COLORS[names[i]], lw=1.6)
cb = fig.colorbar(im, ax=b, fraction=0.025, pad=0.02)
cb.set_label("Within-topology rank (1 = best)")
save(
    fig,
    "02-all-submissions",
    "Final scores reproduce the official leaderboard. SEM describes variation across ten shared topologies; it is not a paired significance test or a hidden-rank forecast.",
)

fig, (a, b) = plt.subplots(1, 2, figsize=(14, 7))
fig.subplots_adjust(top=0.83, bottom=0.15, wspace=0.23)
fig.suptitle("Convergence: the full field and the leading methods", fontsize=22, x=0.07, ha="left")
for ax in [a, b]:
    for n in names:
        ax.plot(minutes, curve[n], color="#b8c0cb", alpha=0.38, lw=0.8)
    for n in HIGHLIGHT:
        ax.plot(minutes, curve[n], "-o", color=COLORS[n], label=LABELS[n], lw=2.2, ms=4)
    ax.set_xlabel("Scored minutes")
    ax.set_ylabel("Mean best feasible loss")
    ax.set_xticks(minutes)
    style(ax)
a.set_title("All 43 participants: complete value range", loc="left")
b.set_ylim(-0.04, 0.6)
b.set_title("Zoom: leading methods (0 to 0.6 region)", loc="left")
b.legend(fontsize=9, loc="upper right")
save(
    fig,
    "03-convergence",
    "Early checkpoints may overestimate the true best feasible loss; 240-minute endpoints are exact or official fallback scores. Grey: all other participants.",
)

fig, axes = plt.subplots(2, 5, figsize=(18, 8))
fig.subplots_adjust(top=0.83, bottom=0.13, hspace=0.4, wspace=0.3)
fig.suptitle("The ten topologies tell different stories", fontsize=23, x=0.07, ha="left")
for run, ax in enumerate(axes.flat, 1):
    for n in ["s_boehler", "bohanlyu", "jagarwal"]:
        rows = [r for r in checkpoints if r["participant_id"] == n and int(r["run_number"]) == run]
        vals = [number(r, "best_feasible_loss") for r in rows]
        ax.plot(minutes, vals, "-o", lw=2, ms=3, color=COLORS[n], label=LABELS[n])
    ax.set_title(f"Run {run}", loc="left")
    ax.set_xticks([15, 120, 240])
    style(ax)
    if run > 5:
        ax.set_xlabel("Scored minutes")
    if run in [1, 6]:
        ax.set_ylabel("Best feasible loss")
handles, labels = axes.flat[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.92), ncol=3)
save(
    fig,
    "04-per-topology",
    "Each panel has its own y-axis range. Early values may be sampled upper bounds. Topology identities are in seeds.csv; all are retired Round 1 evaluation topologies.",
)

fig, axes = plt.subplots(1, 2, figsize=(13, 6))
fig.subplots_adjust(top=0.78, bottom=0.17, wspace=0.27)
fig.suptitle("Our new submission: separate development evidence", fontsize=21, x=0.07, ha="left")
for ax, (path, receipt), title, control, label in zip(
    axes,
    development(),
    ["EXP109 · against the public reference", "EXP112 · against our old submission"],
    ["rank4", "control"],
    ["Public reference", "Our old submission"],
):
    for i, result in enumerate(receipt["results"]):
        rows = {r["method"]: r for r in result["rows"]}
        values = [rows[control]["checkpoints"]["14400"], rows["rank4_mixed_age"]["checkpoints"]["14400"]]
        ax.plot([i - 0.15, i + 0.15], values, color="#aab6c2", lw=2)
        ax.scatter(
            i - 0.15,
            values[0],
            color="#1766ab" if control == "rank4" else "#c34f27",
            s=85,
            label=label if i == 0 else None,
        )
        ax.scatter(i + 0.15, values[1], color="#087d68", marker="D", s=65, label="New method" if i == 0 else None)
        for x, y in zip([i - 0.15, i + 0.15], values):
            ax.annotate(f"{y:.3f}", (x, y), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=10)
    ax.set_xticks([0, 1], [str(r["topology"]) for r in receipt["results"]])
    ax.set_xlim(-0.5, 1.5)
    ax.set_title(title, loc="left")
    ax.set_xlabel("Fresh development topology")
    ax.set_ylabel("Four-hour feasible loss")
    ax.legend(loc="lower left", fontsize=9)
    ax.margins(y=0.25)
    style(ax)
save(
    fig,
    "05-new-submission-evidence",
    "A100 development results on different topologies from the official H100 leaderboard. Two pairs per comparator; not an official score or a predicted rank.",
)
pdf.close()
print(OUT)
