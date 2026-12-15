"""Figures 1-4 of the paper: one of our designs, resonance windows, the official result, and what each change gave.

Run from the repository root after analysis.py and design_data.py:
  .venv/bin/python docs/publications/preprint-202612/paper/figures_story.py
Inputs: design-data.json and numbers.json (this folder), the official Round-4 export and our solver rerun.
"""
import csv
import json
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from figures import ACC, COLOR, GREY, INK, LIGHT, save  # noqa: E402  (shared style)

from optical_layout import layout  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = ".journal/day-review-20261011/fused2/data/official-round4"
RERUN = ".journal/day-review-20261011/fused2/data/r4-dff-20261029"
EVAL = [f"r4-c{i}" for i in range(3, 11)]
MID = "#5c5c5c"


def rows(path):
    return list(csv.DictReader(open(path)))


# ---------------------------------------------------------------- F1: one of our designs
MINUS = lambda x, f=".3f": format(x, f).replace("-", "\u2212")


def f1():
    DD = json.load(open(os.path.join(HERE, "design-data.json")))
    D = DD["designs"][DD["showcase"]]
    fig = plt.figure(figsize=(7.1, 2.35))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.47, 1.14, 1.0], wspace=0.49)
    a, b, c = (fig.add_subplot(g) for g in gs)
    layout(a, D)
    a.set_title(f"(a) Design on {DD['showcase'][3:]}", fontsize=8.5, loc="left")
    f, s, v = (np.array(D[k]) for k in ("freq_hz", "asd_design", "asd_voyager"))
    b.loglog(f, v, color=INK, lw=1.0, ls="--")
    b.loglog(f, s, color=ACC, lw=1.3)
    b.fill_between(f, s, v, where=s < v, color=ACC, alpha=0.12, lw=0)
    i = np.argmin(np.abs(f - 3000))
    b.text(f[i], v[i] * 1.6, "Voyager", fontsize=7.5, ha="right", va="bottom", color=INK)
    j = np.argmin(np.abs(f - 150))
    b.text(f[j], s[j] / 2.2, f"this design\nloss {MINUS(D['loss'])}", fontsize=7.5, ha="center", va="top", color=ACC)
    b.set_xlim(20, 5000), b.set_ylim(min(s.min(), v.min()) / 6, max(s.max(), v.max()) * 1.5)
    b.set_xlabel("frequency (Hz)"), b.set_ylabel(r"strain noise (1/$\sqrt{\mathrm{Hz}}$)")
    b.set_title("(b) Strain noise", fontsize=8.5, loc="left")
    ds = [DD["designs"][f"r4-c{i}"] for i in range(1, 11)]
    c.axvline(0, color=GREY, lw=0.5, ls=":")
    for i, row in enumerate(ds, 1):
        if row["n_light"] != len(row["light"]) or not all(k.startswith("m") for k in row["light"]):
            raise ValueError(f"c{i}: regenerate the mirror-only ablation with make physics")
        col = ACC if row is D else INK
        x1, x2 = row["squeezers_off_dloss"], row["heavy_dloss"]
        c.plot([x1, x2], [i, i], lw=0.65, color=ACC if row is D else LIGHT)
        c.scatter([x1, x2], [i, i], s=12, facecolors=["white", col], ec=col, lw=0.7, zorder=3)
    c.set_yticks(range(1, 11), [f"c{i}" for i in range(1, 11)], fontsize=7)
    c.get_yticklabels()[ds.index(D)].set_color(ACC)
    c.tick_params(axis="y", length=0)
    c.spines["left"].set_visible(False)
    c.set_ylim(10.65, -1.6), c.set_xlim(-0.23, 3.55)
    for y, lab, fc in [(-1, "Squeezers off", "white"), (0, "Heavier mirrors", INK)]:
        c.scatter(0, y, s=12, fc=fc, ec=INK, lw=0.7)
        c.text(0.25, y, lab, fontsize=7.3, va="center")
    c.set_xlabel("change in loss"), c.set_title("(c) Perturbation tests", fontsize=8.5, loc="left")
    save(fig, "F1-design.pdf")
    light = [max((m["power_w"] for m in d["light"].values() if m["mass_kg"] < 1), default=0) for d in ds]
    nl = [len(d["light"]) for d in ds]
    return dict(n=len(ds), loss=D["loss"], case=DD["showcase"][3:], heavy=[min(d["heavy_dloss"] for d in ds), max(d["heavy_dloss"] for d in ds)],
                nosq=[min(d["squeezers_off_dloss"] for d in ds), max(d["squeezers_off_dloss"] for d in ds)],
                over1mw=[min(d["n_over_1mw"] for d in ds), max(d["n_over_1mw"] for d in ds)],
                light_mw=[min(light) / 1e6, max(light) / 1e6], n_light=[min(nl), max(nl)])


# ---------------------------------------------------------------- F2: resonance windows
def f2():
    DD = json.load(open(os.path.join(HERE, "design-data.json")))
    D = DD["designs"][DD["showcase"]]
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.8, 2.3), gridspec_kw=dict(wspace=0.3))
    sc = np.array(D["tuning_scan"], dtype=float)
    d, y, ok = sc[:, 0], sc[:, 1], sc[:, 2] > 0
    base = y[d == 0][0]
    for sgn, col in ((-1, ACC), (1, GREY)):
        k = np.sign(d) == sgn
        x_, y_, f_ = np.abs(d[k]), y[k], ok[k]
        o = np.argsort(x_)
        x_, y_, f_ = x_[o], y_[o], f_[o]
        seg = f_[:-1] & f_[1:]  # a segment is solid when both ends are feasible
        i = 0
        while i < len(seg):  # draw runs of equal feasibility as one line so the dash pattern stays visible
            j = i
            while j + 1 < len(seg) and seg[j + 1] == seg[i]:
                j += 1
            a.plot(x_[i:j + 2], y_[i:j + 2], color=col, lw=1.2, ls="-" if seg[i] else (0, (2.5, 1.5)), zorder=2)
            i = j + 1
    a.plot([], [], color=ACC, lw=1.2, label="tuning lowered")
    a.plot([], [], color=GREY, lw=1.2, label="tuning raised")
    a.plot([], [], color=INK, lw=1.0, ls=(0, (2, 1.5)), label="dashed: over a power limit")
    a.axhline(base, color=GREY, lw=0.5, ls=":")
    j = np.argmin(np.abs(d + 10 ** -5.5))
    assert ok[j]
    a.scatter(-d[j], y[j], s=13, color=ACC, zorder=4)
    a.annotate(f"+{y[j] - base:.3f} loss", xy=(-d[j], y[j]), xytext=(4e-7, 1.05), fontsize=7.5,
               color=ACC, arrowprops=dict(arrowstyle="-", lw=0.6, color=ACC))
    a.text(2.4, base + 0.12, f"baseline {MINUS(base)}", fontsize=7.5, color=MID, ha="right")
    a.set_xscale("log"), a.set_xlim(1e-7, 3.2)
    a.legend(fontsize=7, loc="upper left", handlelength=2.0)
    a.set_ylim(base - 0.2, max(y) + 0.5 * (max(y) - base))
    a.set_title(f"(a) Detuning one mirror ({D['scan_power_w'] / 1e6:.1f} MW)", fontsize=8.5, loc="left")
    a.set_xlabel("absolute offset (degrees)"), a.set_ylabel("loss without the power penalty")
    dist = np.sort(np.array(DD["library"]["distances_deg"]))
    q = np.logspace(-8, np.log10(90), 300)
    b.plot(q, np.searchsorted(dist, q) / len(dist), color=ACC, lw=1.3, label=f"our library ({DD['library']['designs']} designs)")
    b.plot(q, q / 90, color=INK, lw=1.0, ls="--", label="uniform random setting")
    b.axvline(0.01, color=GREY, lw=0.5, ls=":")
    frac = np.searchsorted(dist, 0.01) / len(dist)
    b.text(0.012, frac - 0.08, f"{frac:.0%} within 0.01°", fontsize=7.5, color=ACC, va="top")
    b.set_xscale("log"), b.set_xlim(1e-8, 90), b.set_ylim(0, 1.02)
    b.set_xlabel("distance from a multiple of 180° (degrees)"), b.set_ylabel("fraction of tunings")
    b.legend(fontsize=7, loc="upper left"), b.set_title("(b) Mirror tunings in our library", fontsize=8.5, loc="left")
    save(fig, "F2-resonance.pdf")
    k = (d < 0) & ok
    xl, dl = np.log10(-d[k]), y[k] - base
    o = np.argsort(xl)
    xl, dl = xl[o], dl[o]
    i = int(np.argmax(dl >= 0.1))  # first offset at which lowering the tuning costs 0.1 (interpolated in log offset)
    win = 10 ** (xl[i - 1] + (0.1 - dl[i - 1]) / (dl[i] - dl[i - 1]) * (xl[i] - xl[i - 1])) if i else 10 ** xl[0]
    raised = d[(d > 0)]
    return dict(window_deg=win, within_001=float(frac), n_tunings=len(dist), base=float(base),
                designs=DD["library"]["designs"], mw=D["scan_power_w"] / 1e6,
                raised_all_infeasible=bool(not ok[d > 0].any()), raised_min=float(raised.min()),
                lowered_feasible_max=float(-d[(d < 0) & ok].min()))


# ---------------------------------------------------------------- F3: the official result
def f3():
    summ = defaultdict(dict)
    for r in rows(f"{OFF}/checkpoint_summary.csv"):
        if int(r["runs_with_value"]) == 10:
            summ[r["participant_id"]][int(r["elapsed_minutes"])] = float(r["mean_best_feasible_loss"])
    board = rows(f"{OFF}/leaderboard.csv")
    rank = {r["participant_id"]: int(r["rank"]) for r in board}
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.8, 2.4), gridspec_kw=dict(width_ratios=[1.25, 1], wspace=0.53))
    mins = [15, 30, 60, 120, 180, 240]
    top = 0.6
    above = sum(1 for team, s in summ.items() if all(v > top for v in s.values()))
    for team, s in summ.items():
        if rank[team] in (1, 13):
            continue
        col, lw, z = (MID, 0.9, 2) if rank[team] in (2, 3) else (LIGHT, 0.5, 1)
        a.plot(mins, [s.get(m, np.nan) for m in mins], color=col, lw=lw, zorder=z)
    for team, col, lab, dy in (("seament", INK, "first place", 0.0), ("s_boehler", ACC, "our entry", 0.0)):
        s = summ[team]
        a.plot(mins, [s[m] for m in mins], color=col, lw=1.6, zorder=4, marker="o", ms=2.5)
        a.text(255, s[240] + dy, f"{lab}\n{MINUS(s[240])}", color=col, ha="left", va="center", fontsize=7.5)
    a.text(16, summ["asuka"][15] + 0.07, "2nd and 3rd place", color=MID, va="bottom", fontsize=7)
    a.axhline(0, color=GREY, lw=0.5, ls=":")
    a.set_xscale("log"), a.set_xlim(14, 250), a.set_ylim(-1.0, top)
    a.spines["bottom"].set_bounds(14, 250)
    a.set_xticks(mins, ["15", "30", "60", "120", "180", "240"]), a.minorticks_off()
    a.set_xlabel("minutes of the four-hour budget"), a.set_ylabel("mean best feasible loss")
    a.set_title("(a) Official checkpoints (detail)", fontsize=8.5, loc="left")
    v = np.array([float(r["mean_feasible_loss"]) for r in board])
    k = np.arange(1, len(v) + 1)
    cap = 0.8
    b.scatter(k[v <= cap], v[v <= cap], s=7, color=LIGHT, ec="none")
    b.scatter(k[v > cap], np.full((v > cap).sum(), cap), s=9, marker="^", color=LIGHT, ec="none")
    b.scatter([1], [v[0]], s=14, color=INK, zorder=3)
    b.scatter([13], [v[12]], s=18, color=ACC, zorder=3)
    b.annotate(f"ours, 13th of {len(v)}", (13, v[12]), (24, -0.62), fontsize=7.5, color=ACC,
               arrowprops=dict(arrowstyle="-", color=ACC, lw=0.5))
    b.axhline(0, color=GREY, lw=0.5, ls=":")
    b.text(len(v), 0.03, f"{(v < 0).sum()} teams below zero", ha="right", va="bottom", fontsize=7, color=GREY)
    b.text(len(v), cap + 0.02, f"{(v > cap).sum()} teams above {cap} (triangles)", ha="right", va="bottom",
           fontsize=7, color=GREY)
    b.set_xlim(0, len(v) + 2), b.set_ylim(-1.0, cap + 0.15)
    b.set_xlabel("rank"), b.set_title("(b) Four-hour score of every team", fontsize=8.5, loc="left")
    save(fig, "F3-result.pdf")
    return dict(above=above)


# ---------------------------------------------------------------- F4: what each change gave, same topologies
def f4():
    N = json.load(open(os.path.join(HERE, "numbers.json")))
    seeds = {f"r4-c{r['run_number']}": r for r in rows(f"{OFF}/seeds.csv")}
    off = defaultdict(dict)
    for r in rows(f"{OFF}/runs.csv"):
        off[r["participant_id"]][f"r4-c{r['run_number']}"] = float(r["score_loss"])
    rerun = {c: json.load(open(f"{RERUN}/r4fr3dff-c{c[4:]}/result.json"))["best"] for c in EVAL}
    for c in EVAL:
        assert int(json.load(open(f"{RERUN}/r4fr3dff-c{c[4:]}/result.json"))["topology_seed"]) == \
            int(seeds[c]["topology_seed"])
    q = lambda arm: {c: N["runs"][arm][c]["best"] for c in EVAL}
    ladder = [("Official", off["s_boehler"], COLOR["adam"], True),
              ("Fast solver", rerun, COLOR["adam"], False),
              ("Random starts\nHalving", q("uniform-192-halving"), COLOR["uniform-192-halving"], False),
              ("Random starts\nBranching", q("uniform-192-branch"), COLOR["uniform-192-branch"], False),
              ("Library starts\nHalving", q("donor-192-halving"), COLOR["donor-192-halving"], False),
              ("Library starts\nBranching", q("donor-192-branch"), COLOR["donor-192-branch"], False),
              ("First place", off["seament"], INK, True)]
    fig, ax = plt.subplots(figsize=(6.75, 1.94))
    header = ax.get_xaxis_transform()
    for left, right, title in [(0, 1, "Our entry (Adam)"), (2, 5, "Quasi-Newton (192 starts)"), (6, 6, "VALLEY")]:
        ax.text((left + right) / 2, 1.39, title, transform=header, ha="center", weight="bold")
        ax.plot([left - 0.45, right + 0.45], [1.35, 1.35], transform=header, color=MID, lw=0.55, clip_on=False)

    # Keep the topology order fixed across columns, leaving the centre clear for the mean.
    side = np.linspace(0.135, 0.39, len(EVAL) // 2)
    offsets = np.r_[-side[::-1], side]
    for i, (lab, d, col, official) in enumerate(ladder):
        vals = np.array([d[c] for c in EVAL])
        m = vals.mean()
        ax.text(i, 1.22, lab, fontsize=8, transform=header, ha="center", va="center", linespacing=1.05)
        ax.text(i, 1.055, MINUS(m), transform=header, ha="center", va="center", color=col, weight="bold", fontsize=9.5)
        ax.scatter(i + offsets, vals, s=12, color="#959595", ec="none", zorder=2)
        ax.scatter(i, m, s=38, fc="white" if official else col, ec=col, lw=1.2, zorder=3)
    ax.set_xlim(-0.5, len(ladder) - 0.5)
    ax.set_ylim(-1.08, 0.0)
    ax.set_xticks([])
    ax.set_yticks(np.linspace(-1, 0, 6))
    ax.set_ylabel("Best feasible loss (lower is better)")
    ax.spines["bottom"].set_visible(False)
    ax.grid(axis="y", color="#dedede", lw=0.45, zorder=0)
    for i in range(1, len(ladder)):
        ax.axvline(i - 0.5, ymax=1.31, clip_on=False, color="#bdbdbd" if i in (2, 6) else "#e4e4e4", lw=0.5)
    save(fig, "F4-ladder.pdf")
    lo = min(min(d[c] for c in EVAL) for _, d, *_ in ladder)
    hi = max(max(d[c] for c in EVAL) for _, d, *_ in ladder)
    assert -1.08 < lo and hi < 0.0, (lo, hi)  # every run is inside the axis
    return {lab: float(np.mean([d[c] for c in EVAL])) for lab, d, *_ in ladder}


def macros(a, b, c3, d):
    """figdata.tex: the numbers the text quotes from Figures 1-4."""
    nc = lambda k, v: f"\\newcommand{{\\{k}}}{{{v}}}"
    m = lambda x: f"{x:.3f}".replace("-", "$-$")
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    nosq = max(abs(x) for x in a["nosq"])
    win = f"{b['window_deg']:.0e}"
    lines = ["% Generated by figures_story.py; do not edit by hand.",
             nc("DesNWord", words[a["n"]]), nc("HeavyLo", f"{a['heavy'][0]:.1f}"), nc("HeavyHi", f"{a['heavy'][1]:.1f}"),
             nc("NoSqMax", f"{np.ceil(nosq * 1000) / 1000:.3f}"), nc("MwLo", a["over1mw"][0]),
             nc("MwHi", a["over1mw"][1]), nc("ShowLoss", m(a["loss"])), nc("ShowCase", a["case"]),
             nc("LightMwLo", f"{a['light_mw'][0]:.1f}"), nc("LightMwHi", f"{a['light_mw'][1]:.1f}"),
             nc("LightNLo", words[a["n_light"][0]]), nc("LightNHi", words[a["n_light"][1]]),
             nc("WinDeg", "$" + win.split("e")[0] + r"\times10^{" + str(int(win.split("e")[1])) + "}$"),
             nc("LowFeasMax", "$10^{" + str(int(round(np.log10(b["lowered_feasible_max"])))) + "}$"),
             nc("LibPct", round(100 * b["within_001"])),
             nc("LibTunings", f"{b['n_tunings']:,}".replace(",", "{,}")), nc("LibDesigns", b["designs"]),
             nc("ScanMw", f"{b['mw']:.1f}"), nc("TeamsAbove", c3["above"])]
    lines += [nc(k, m(v)) for k, v in zip(("LadEntry", "LadSolver", "LadHalv", "LadBranch", "LadLib", "LadLibBranch", "LadFirst"),
                                         d.values(), strict=True)]
    open(os.path.join(HERE, "figdata.tex"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    a, b, c3, d = f1(), f2(), f3(), f4()
    assert b["raised_all_infeasible"], "the text says every raised tuning is over a power limit"
    print(a, b, c3, d)
    macros(a, b, c3, d)
