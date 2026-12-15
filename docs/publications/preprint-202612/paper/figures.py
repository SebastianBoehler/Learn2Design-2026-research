"""Figures for the December 2026 preprint, drawn from numbers.json and the raw result.json curves.

Run from the repository root after analysis.py:
  .venv/bin/python docs/publications/preprint-202612/paper/figures.py
Writes figs/F5-branching.pdf and figs/F6-paired.pdf; figures_story.py draws F1-F4.
One colour per method in F4-F6: random branching red, library starts black or teal, trimming greys, Adam brown.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = ".journal/day-review-20261011/fused2/data/lab/raw"
N = json.load(open(os.path.join(HERE, "numbers.json")))
ACC, INK, GREY, LIGHT = "#A51E37", "#222222", "#8a8a8a", "#d4d4d4"
COLOR = {"donor-192-branch": "#00695e", "uniform-192-branch": ACC, "uniform-768-branch": "#d98c9a", "uniform-192-trim": "#5c5c5c",
         "uniform-768-trim": "#ababab", "uniform-192-halving": "#7d6b9e", "donor-192-halving": INK, "adam": "#806039"}
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral"],
                     "mathtext.fontset": "stix", "font.size": 8.5, "axes.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "legend.frameon": False, "pdf.fonttype": 42})


def save(fig, name):
    fig.savefig(os.path.join(HERE, "figs", name), bbox_inches="tight")
    plt.close(fig)


def bests(arm):
    return {c: v["best"] for c, v in N["runs"][arm].items()}


# ---------------------------------------------------------------- F6: paired per-layout losses
REF = json.load(open(os.path.join(HERE, "rescore-best.json")))
REF_BAD = {(v["arm"], v["case"]) for v in REF.values() if not v["feasible"]}


def dumbbell(ax, a_arm, b_arm, a_lab, b_lab, title, contrast, extra=None):
    A, B = bests(a_arm), bests(b_arm)
    ca, cb = COLOR[a_arm], COLOR[b_arm]
    E = bests(extra[0]) if extra and N["runs"].get(extra[0]) else {}
    cases = [f"r4-c{i}" for i in range(1, 11)]
    for i, c in enumerate(cases):
        dev = c in N["case_sets"]["development"]
        if c in A and c in B:
            ax.plot([i, i], [B[c], A[c]], color=LIGHT if dev else "#9a9a9a", lw=0.8, zorder=1)
        if c in B:
            ax.scatter(i, B[c], s=16, marker="o", fc="white" if dev else cb, ec=cb, lw=0.7, zorder=2)
        if c in A:
            ax.scatter(i, A[c], s=16, marker="o", fc="white" if dev else ca, ec=ca, lw=0.7, zorder=3)
        for arm, V in ((a_arm, A), (b_arm, B)):
            if (arm, c) in REF_BAD and c in V:
                ax.text(i + 0.16, V[c], "\u2020", fontsize=9.5, va="center", color=INK, weight="bold")
        if c in E:
            ax.scatter(i + 0.22, E[c], s=13, marker="D", fc="white", ec=ACC, lw=0.7, zorder=3)
    ax.set_xticks(range(10), [f"c{i}" for i in range(1, 11)], fontsize=7)
    ax.axvspan(-0.5, 1.5, color="#f4f4f4", zorder=0, lw=0)
    ax.set_xlim(-0.6, 9.6), ax.set_ylim(-1.04, -0.33)
    k = N["contrasts"][contrast]
    ax.set_title(f"{title}\nc3–c10: {k['mean']:+.3f} ± {k['se']:.3f}, n = {k['n']}".replace("-", "\u2212"),
                 fontsize=7.5, loc="left")
    ax.scatter([], [], s=16, c=ca, label=a_lab), ax.scatter([], [], s=16, c=cb, label=b_lab)
    if E:
        ax.scatter([], [], s=13, marker="D", fc="white", ec=ACC, lw=0.7, label=extra[1])
    ax.legend(loc="upper left", bbox_to_anchor=(0.18, 1.0), fontsize=7, handletextpad=0.2, borderaxespad=0.2)


def f6():
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 2.6), sharey=True, gridspec_kw=dict(wspace=0.14))
    dumbbell(axs[0], "uniform-192-branch", "uniform-192-trim", "branching, 192", "trimming, 192",
             "(a) Branching vs trimming, 192 lanes", "branch_vs_trim_192",
             extra=("uniform-192-branch-repeat", "branching, 192, repeat"))
    dumbbell(axs[1], "uniform-192-trim", "uniform-768-trim", "trimming, 192", "trimming, 768",
             "(b) Lane count alone", "trim_192_vs_768")
    dumbbell(axs[2], "donor-192-branch", "uniform-192-branch", "library starts", "random starts",
             "(c) Branching from 192 starts", "library_branch_vs_random_branch")
    axs[0].set_ylabel("best feasible loss at 4 h (lower is better)")
    for ax in axs:
        ax.text(0.5, -0.36, "dev.", ha="center", va="top", fontsize=6.5, color=GREY)
    save(fig, "F6-paired.pdf")


# ---------------------------------------------------------------- F5: branching over time
def curve(arm, case):
    run = N["runs"][arm][case]
    r = json.load(open(f"{RAW}/{run['batch']}/{run['key']}/result.json"))
    t, y = np.array(r["curve"]).T
    return t, np.minimum.accumulate(y), r


def f5():
    arms = [("uniform-768-trim", "trimming, 768", "-."), ("uniform-768-branch", "branching, 768", "-."),
            ("uniform-192-trim", "trimming, 192", "-"), ("uniform-192-branch", "branching, 192", "-"),
            ("donor-192-halving", "library starts, halving, 192", "--")]
    cases = [c for c in N["case_sets"]["primary"] if all(c in N["runs"][a] for a, *_ in arms)]
    grid = np.linspace(0, 14400, 600)
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.8, 2.5), gridspec_kw=dict(width_ratios=[1.3, 1], wspace=0.3))
    for arm, lab, ls in arms:
        rows = []
        for c in cases:
            t, y, _ = curve(arm, c)
            idx = np.searchsorted(t, grid, side="right") - 1
            rows.append(np.where(idx >= 0, y[np.clip(idx, 0, None)], np.nan))
        rows = np.array(rows)
        ok = ~np.isnan(rows).any(axis=0)
        a.plot(grid[ok] / 3600, rows[:, ok].mean(axis=0), color=COLOR[arm], ls=ls, lw=1.4, label=lab)
    for arm, y0, lab in (("uniform-192-branch", -1.04, "192 lanes"), ("uniform-768-branch", -1.04, "768 lanes")):
        cut = [N["runs"][arm][c]["first_cut_seconds"] / 3600 for c in cases]
        a.plot([min(cut), max(cut)], [y0, y0], color=COLOR[arm], lw=3, solid_capstyle="butt")
        right = arm == "uniform-192-branch"
        a.text(max(cut) + 0.05 if right else min(cut) - 0.05, y0, lab, fontsize=7, va="center",
               ha="left" if right else "right", color="#505050")
    a.set_xlim(0, 4), a.set_ylim(-1.08, 0.2), a.set_xticks([0, 1, 2, 3, 4])
    a.set_xlabel("hours on the scored clock"), a.set_ylabel("mean best feasible loss, c3–c10")
    a.legend(fontsize=7, loc="upper left", bbox_to_anchor=(0.27, 0.79), handlelength=1.9,
             labelspacing=0.3)
    a.set_title("(a) Loss over time, random and library starts", fontsize=8.5, loc="left")
    # (b) copies per branching round in every 192-lane run on c3-c10
    pts = []
    for arm in ("uniform-192-branch", "uniform-192-branch-repeat"):
        for c in cases:
            r = N["runs"][arm][c]
            R = json.load(open(f"{RAW}/{r['batch']}/{r['key']}/result.json"))
            pts += [(e["t"] / 3600, len(e.get("copies") or [])) for e in R["phase_log"] if e["phase"] == "branch"]
    t, k = np.array(pts).T
    rng = np.random.default_rng(0)
    b.scatter(t, k + rng.uniform(-0.18, 0.18, len(k)), s=6, color=ACC, alpha=0.45, ec="none")
    b.set_xlim(0, 4), b.set_xticks([0, 1, 2, 3, 4]), b.set_ylim(-0.6, 8.6), b.set_yticks(range(0, 9, 2))
    b.set_xlabel("hours on the scored clock"), b.set_ylabel("lanes replaced by copies")
    b.set_title(f"(b) Every branching round, {len(cases) * 2} runs", fontsize=8.5, loc="left")
    save(fig, "F5-branching.pdf")
    return dict(cases=cases, rounds=len(k), zero=int((k == 0).sum()))


if __name__ == "__main__":
    f6()
    print("F5:", f5())
