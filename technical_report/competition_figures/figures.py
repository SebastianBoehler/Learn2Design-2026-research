"""Figures for the Learn2Design technical report (submission format: 11 pt, single column, 16 cm text width).

Style: tueplots NeurIPS font bundle with the figures4papers semantic palette (blue = our method, red = baselines and
contrasts, neutral = background). Run from the repo root:  .venv-fig/bin/python technical_report/competition_figures/figures.py

Data sources (all from our logged runs):
* r3_s2ft_reference.json: S2fT, original Differometor, H100, the 10 Round 3 topologies with official optimizer seeds,
  4 h (Ferranti r3s2ft-*, pulled Oct 17; extracted from .journal/day-review-20261011/tools/fer-rows.json).
* fast_runs(): same topologies, seeds, GPU and wall clock on differometor-fast main f6c48a2 (Ferranti fr3dff-c*, and
  ecapdff-c* capped at the reference run's evaluation count), .journal/day-review-20261011/fused2/data/results/dff-20261026.
* official-round4: the organisers' final-round data for submission 629 (upstream f071e0b2, Oct 27), Fig. 2.
* fresh-629-449: final method vs inherited incumbent on 20 fresh pilot topologies (Galvani A100, seed 2026102201, 4 h).
* PANEL7 (no longer plotted): fresh panel 7, 4 h, optimizer seed 20261013, incumbent (exact 449) vs our endpoint-library arm MAL3-v4
  (docs/research/2026-10-09-claude-continuation.md, x13 table).
* Band runs: .journal/day-review-20261011/fused2/data/results/galvani-20261021.jsonl (t1A/t1B/t1C, 2 h).
* Band designs: verified rows in .journal/day-review-20261011/fused2/data/verify/ (t2_all, t1_bands, r3_fac1).
* GraviTune re-score: docs/research/data/2026-10-20-gravitune-bands-rescore.json.
"""

import json
import re
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from tueplots import bundles

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
OFFICIAL = ROOT / ".journal/day-review-20261011/fused2/data/official-round4"
PAL = dict(
    blue="#0F4D92", blue2="#3775BA", red="#B64342", red2="#E9A6A1", neutral="#CFCECE", dark="#4D4D4D", grid="#EDEDED"
)
RC = {
    **bundles.neurips2024(usetex=True, family="serif"),
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "font.size": 8.5,
    "axes.labelsize": 8.5,
    "axes.titlesize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
}
W = 6.3  # text width in inches (21 cm A4 minus 2 x 2.5 cm)

PANEL7 = {
    415253520: (0.3395, 0.1701),
    981693574: (0.3178, -0.2185),
    1234557636: (0.1523, 0.1048),
    1310678489: (-0.0607, 0.1948),
    1515647314: (0.2963, 0.0587),
    1887827596: (0.0670, -0.1597),
    1956651044: (-0.1524, -0.1628),
    2058859115: (0.1601, 0.0195),
}
VERIFY = ROOT / ".journal/day-review-20261011/fused2/data/verify"


def verified_bands():
    """Best design per band among those re-evaluated by the reference, a refined reference and our solver, all feasible."""
    best = {}
    for f in ("t2_all", "t1_bands"):
        for v in map(json.loads, open(VERIFY / f"{f}.jsonl")):
            if v["feasible_plain"] and v["feasible_refined"] and v["feasible_fast"]:
                best[v["band"]] = min(best.get(v["band"], 9.0), v["loss_refined"])
    best["broadband"] = min(
        v["loss_refined"] for v in map(json.loads, open(VERIFY / "r3_fac1.jsonl")) if v["feasible_refined"]
    )
    return best


def official_runs():
    """Official final-round (Round 4) checkpoints of our submission 629: {run: [(minutes, best feasible loss)]}."""
    import csv

    rows = csv.DictReader(open(OFFICIAL / "s_boehler" / "checkpoints.csv"))
    runs = defaultdict(list)
    for r in rows:
        if r["best_feasible_loss"]:
            runs[int(r["run_number"])].append((float(r["elapsed_minutes"]), float(r["best_feasible_loss"])))
    return {k: sorted(v) for k, v in runs.items()}


def fig_challenge():
    runs = official_runs()
    with plt.rc_context(RC):
        fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.5), gridspec_kw=dict(width_ratios=[1.45, 1.0]))
        # (a) official checkpoints (15-180 min: conservative upper bounds; 240 min: the final run score)
        for k in sorted(runs):
            t, v = zip(*runs[k])
            a.plot(np.array(t) / 60, v, color=PAL["blue2"], lw=0.6, alpha=0.45)
        grid = sorted({t for c in runs.values() for t, _ in c})
        mean = [np.mean([dict(c)[g] for c in runs.values()]) for g in grid]
        a.plot(
            np.array(grid) / 60, mean, color=PAL["blue"], lw=1.8, marker="o", ms=3, label=f"mean of {len(runs)} runs"
        )
        a.annotate(
            f"{mean[-1]:.3f}",
            (grid[-1] / 60, mean[-1]),
            xytext=(-2, 9),
            textcoords="offset points",
            ha="right",
            fontsize=7.5,
            color=PAL["blue"],
            bbox=dict(fc="white", ec="none", pad=0.6),
        )
        for x, lab in ((4 * 0.33, "commit"), (4 * 0.75, "annealing")):
            a.axvline(x, color=PAL["dark"], lw=0.6, ls=":")
            a.text(x + 0.04, 0.64, lab, fontsize=7.5, color=PAL["dark"], va="center")
        a.axhline(0, color=PAL["dark"], lw=0.5)
        a.set_ylim(-0.8, 0.75)
        a.set_xlim(0, 4)
        a.set_xlabel("wall clock (h), official H100")
        a.set_ylabel("best feasible loss")
        a.set_title("(a) official final round, 10 topologies")
        a.legend(loc="lower left", bbox_to_anchor=(0.1, -0.02))
        # (b) official final loss per topology, sorted, against the best 3x3 design in the public challenge dataset
        fin = np.sort([c[-1][1] for c in runs.values()])
        x = np.arange(len(fin))
        b.scatter(x, fin, color=[PAL["blue"] if v < -0.399 else PAL["blue2"] for v in fin], s=14, zorder=2)
        b.axhline(-0.399, color=PAL["red"], lw=0.9, ls="--", zorder=1)
        b.text(-0.5, -0.399 + 0.05, "best public-dataset design", ha="left", fontsize=7, color=PAL["red"])
        b.axhline(0, color=PAL["dark"], lw=0.5)
        b.set_ylim(-0.8, 0.5)
        b.set_xticks([])
        b.set_xlim(-0.8, len(fin) - 0.2)
        b.set_xlabel("final-round topologies, sorted")
        b.set_ylabel("official score at 4 h")
        b.set_title("(b) final loss per topology")
        fig.savefig(OUT / "fig_challenge.pdf")
        plt.close(fig)


def run_rows():
    rows = [
        json.loads(l) for l in open(ROOT / ".journal/day-review-20261011/fused2/data/results/galvani-20261021.jsonl")
    ]
    arms = defaultdict(dict)
    for r in rows:
        m = re.search(r"/(t1A|t1B|t1C)-(29_166|supernova|post_merger)-c(\d+)/", r["path"])
        if m and r.get("status") == "success" and r.get("best") is not None:
            arms[(m.group(1), m.group(2))][int(m.group(3))] = r["best"]
    return arms


def fast_runs(arm):
    rows = [
        json.loads(l)
        for l in open(ROOT / ".journal/day-review-20261011/fused2/data/results/dff-20261026/summary.jsonl")
    ]
    return {
        int(re.search(r"-c(\d+)-", r["job"]).group(1)): r["best"]
        for r in rows
        if r["job"].startswith(f"l2d-{arm}-") and r["status"] == "success"
    }


def fig_speed():
    """Same final method, reference vs fast solver (and capped at the reference's evaluations), paired per case;
    evaluation set, H100, 4 h."""
    ref = {int(c): r["best"] for c, r in json.load(open(OUT / "r3_s2ft_reference.json")).items()}
    with plt.rc_context(RC):
        fig, a = plt.subplots(figsize=(2.75, 1.95))
        cols = [
            ("reference\nsimulator", ref, PAL["neutral"]),
            ("fast solver,\nsame evals", fast_runs("ecapdff"), PAL["blue2"]),
            ("fast\nsolver", fast_runs("fr3dff"), PAL["blue"]),
        ]
        for c in range(1, 11):
            a.plot([0, 1, 2], [d[c] for _, d, _ in cols], color=PAL["grid"], lw=0.8, zorder=1)
        for i, (_, d, col) in enumerate(cols):
            v = np.array([d[c] for c in range(1, 11)])
            a.scatter(np.full(10, i), v, color=col, s=12, zorder=2, edgecolor=PAL["dark"] if i == 0 else "none", lw=0.3)
            a.plot([i - 0.18, i + 0.18], [v.mean()] * 2, color=PAL["dark"], lw=1.6, zorder=3)
            a.text(i + 0.22, v.mean(), f"{v.mean():.3f}", va="center", fontsize=7.5, color=PAL["dark"])
        a.set_xticks([0, 1, 2], [c[0] for c in cols])
        a.set_xlim(-0.45, 2.75)
        a.set_ylim(-0.88, -0.25)
        a.set_ylabel("loss at 4 h (H100)")
        fig.savefig(OUT / "fig_speed.pdf")
        plt.close(fig)


def fig_bands():
    gt = json.load(open(ROOT / "docs/research/data/2026-10-20-gravitune-bands-rescore.json"))["bands"]
    grid = json.load(
        open(Path.home() / "Documents/GitHub/differometor-fast/src/differometor_fast/data/gravitune_grids.json")
    )["grids"]

    def gt_best(b):
        v = [gt[b]["full"]["all"]["best"]]
        vac = (gt[b].get("simplified") or {}).get("vac") or {}
        if isinstance(vac, dict) and vac.get("best") is not None:
            v.append(vac["best"])
        return min(v)

    OURS_BANDS = verified_bands()
    bands = sorted(OURS_BANDS, key=lambda b: (grid[b]["lo_hz"], grid[b]["hi_hz"]))
    lab = [
        b.replace("continuous_", "cw")
        .replace("narrow_post_merger", "narrow PM")
        .replace("post_merger", "post-merger")
        .replace("_", "--")
        for b in bands
    ]
    with plt.rc_context(RC):
        fig, (tb, ax) = plt.subplots(1, 2, figsize=(W, 1.40), gridspec_kw=dict(width_ratios=[0.95, 2.05]))
        # (a) band transfer at equal wall clock (2 h), the 10 evaluation-set topologies per band
        arms = run_rows()
        order = [("t1A", "donors", PAL["blue"]), ("t1C", "shuffled", PAL["red2"]), ("t1B", "no donors", PAL["neutral"])]
        tbands = [("29_166", "29--166\nHz"), ("supernova", "super-\nnova"), ("post_merger", "post-\nmerger")]
        rng = np.random.default_rng(0)
        for j, (arm, tl, col) in enumerate(order):
            for i, (band, _) in enumerate(tbands):
                v = np.array(list(arms.get((arm, band), {}).values()))
                if not len(v):
                    continue
                c = i + (j - 1) * 0.26
                tb.scatter(
                    c + rng.uniform(-0.05, 0.05, len(v)),
                    v,
                    s=6,
                    color=col,
                    lw=0,
                    alpha=0.9,
                    label=tl if i == 0 else None,
                    zorder=2,
                )
                tb.plot([c - 0.09, c + 0.09], [np.mean(v)] * 2, color=PAL["dark"], lw=1.2, zorder=3)
        tb.axhline(0, color=PAL["dark"], lw=0.5)
        tb.set_xticks(range(3), [l for _, l in tbands])
        tb.set_ylim(-1.5, 0.5)
        tb.set_ylabel("loss at 2 h")
        tb.set_title("(a) donors vs controls")
        tb.legend(
            loc="lower center",
            ncol=3,
            handletextpad=0.05,
            columnspacing=0.5,
            markerscale=1.6,
            fontsize=6.5,
            borderaxespad=0.2,
        )  # in the empty strip below the data
        x = np.arange(len(bands))
        for i, b in enumerate(bands):
            ax.plot([i, i], [gt_best(b), OURS_BANDS[b]], color=PAL["neutral"], lw=1.0, zorder=1)
        ax.scatter(
            x,
            [gt_best(b) for b in bands],
            marker="s",
            s=12,
            color=PAL["red"],
            label="GraviTune best (re-scored)",
            zorder=2,
        )
        ax.scatter(
            x,
            [OURS_BANDS[b] for b in bands],
            marker="o",
            s=14,
            color=PAL["blue"],
            label="ours, best verified",
            zorder=3,
        )
        ax.axhline(0, color=PAL["dark"], lw=0.5)
        ax.set_xticks(x, lab, rotation=55, ha="right", rotation_mode="anchor")
        ax.set_ylim(-1.5, 1.15)
        ax.set_title("(b) best design per band")
        ax.set_xlim(-0.6, len(bands) - 0.4)
        ax.legend(loc="upper right", ncol=2, fontsize=7)
        fig.savefig(OUT / "fig_bands.pdf")
        plt.close(fig)


def landscape(x):
    """Schematic 1-D loss landscape (illustrative, not measured): many valleys, one broad deep and one narrow deepest."""
    return (
        0.45 * np.sin(1.3 * x)
        + 0.28 * np.sin(3.1 * x + 1)
        + 0.12 * np.sin(7.3 * x + 2)
        - 1.35 * np.exp(-((x - 5.55) ** 2) / 0.018)
        - 0.15 * np.exp(-((x - 3.1) ** 2) / 0.05)
    )


def fig_landscape():
    """Writes fig_landscape.tex: the method as breadth-to-depth on a schematic landscape (TikZ coordinates)."""
    sx, sy, w, gap, r = 0.46, 0.62, 3.68, 0.42, 0.055  # cm per x unit, cm per loss unit, panel width, gap, ball radius
    xs = np.linspace(0, 8, 321)
    mins = [x for x in xs[1:-1] if landscape(x) < landscape(x - 0.025) and landscape(x) < landscape(x + 0.025)]

    def settle(x0):  # descend to the local minimum of the basin the ball landed in
        x = x0
        for _ in range(4000):
            g = (landscape(x + 1e-4) - landscape(x - 1e-4)) / 2e-4
            x -= 0.002 * np.sign(g) if abs(g) > 1e-3 else 0
        return x

    def curve(ox, lo=0, hi=8, scale=1.0, cx=0.0):
        pts = " ".join(f"({ox + (x - cx) * sx * scale:.3f},{landscape(x) * sy:.3f})" for x in np.linspace(lo, hi, 240))
        return rf"\draw[line width=0.7pt, black!70] plot[smooth] coordinates {{{pts}}};"

    def ball(ox, x, style, scale=1.0, cx=0.0, dy=0.0):
        return rf"\fill[{style}] ({ox + (x - cx) * sx * scale:.3f},{landscape(x) * sy + r + dy:.3f}) circle ({r}cm);"

    drops = np.linspace(0.35, 7.65, 16)
    landed = [settle(x) for x in drops]
    depth = {round(m, 1): landscape(m) for m in mins}
    keep3 = sorted(depth, key=depth.get)[:3]
    keep2 = sorted(depth, key=depth.get)[:2]
    L = [r"\begin{tikzpicture}[every node/.style={font=\scriptsize, align=center}]"]
    titles = [
        "1. drop into many basins",
        "2. audition keeps the deep ones",
        "3. commit to the two deepest",
        "4. leader + annealing copy",
    ]
    notes = [
        "$\\le$203 transplants\\\\+ random starts",
        "successive halving\\\\219 $\\to$ 96 $\\to$ 32 $\\to$ 16 chains",
        "$\\le$2 lineages, fresh\\\\moments, from 33\\,\\%",
        "leader keeps its schedule;\\\\copy anneals, from 75\\,\\%",
    ]
    for k in range(4):
        ox = k * (w + gap)
        if k < 3:
            L.append(curve(ox))
        else:  # zoom on the narrow deepest valley
            L.append(curve(ox + w / 2, 4.75, 6.35, 2.3, 5.55))
        L.append(rf"\node[anchor=south] at ({ox + w / 2:.3f},0.55) {{{titles[k]}}};")
        L.append(rf"\node[anchor=north, text=black!65] at ({ox + w / 2:.3f},-0.88) {{{notes[k]}}};")
        if k < 3:
            L.append(
                rf"\draw[-{{Stealth[length=1.6mm]}}, black!50] ({ox + w + 0.06:.3f},0.15) -- ({ox + w + gap - 0.06:.3f},0.15);"
            )
    for x in drops:
        L.append(
            rf"\draw[black!30, densely dotted] ({x * sx:.3f},0.5) -- ({x * sx:.3f},{landscape(x) * sy + 2 * r:.3f});"
        )
        L.append(ball(0, x, "blue!55!black!70"))
    ox = w + gap
    for i, x in enumerate(landed):
        kept = round(x, 1) in keep3 or any(abs(x - m) < 0.1 for m in keep3)
        n = sum(abs(y - x) < 0.05 for y in landed[:i])  # balls already in this basin sit side by side on the wall
        L.append(ball(ox, x + 0.09 * ((n + 1) // 2) * (-1) ** n, "blue!55!black" if kept else "black!25"))
    ox = 2 * (w + gap)
    for m in keep2:
        L.append(ball(ox, m, "blue!55!black"))
    ox = 3 * (w + gap) + w / 2
    L.append(ball(ox, 5.55, "red!65!black", 2.3, 5.55))  # annealing copy at the bottom
    lx = 5.38
    L.append(ball(ox, lx, "blue!55!black", 2.3, 5.55))  # leader on the wall, hopping
    L.append(
        rf"\draw[->, densely dashed, blue!55!black] ({ox + (lx - 5.55) * sx * 2.3:.3f},{landscape(lx) * sy + 2.4 * r:.3f})"
        rf" .. controls +(0.15,0.35) and +(-0.15,0.35) .. ({ox + (5.72 - 5.55) * sx * 2.3:.3f},{landscape(5.72) * sy + 2.4 * r:.3f});"
    )
    L.append(
        rf"\node[anchor=east, text=blue!55!black] at ({ox + (lx - 5.55) * sx * 2.3 - 0.08:.3f},{landscape(lx) * sy + r:.3f}) {{leader}};"
    )
    L.append(rf"\node[anchor=west, text=red!65!black] at ({ox + 0.12:.3f},{landscape(5.55) * sy + r:.3f}) {{copy}};")
    L.append(r"\end{tikzpicture}")
    (OUT / "fig_landscape.tex").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    fig_landscape()
    fig_challenge()
    fig_speed()
    fig_bands()
    print("figures written to", OUT)
