"""Figures for the technical report draft (Oct 21, 2026).

Style: tueplots NeurIPS bundle (sizes, fonts) with the figures4papers semantic palette (blue = our method,
red = baselines/contrasts, neutral = background). Run from the repo root with the figure venv:
    .venv-fig/bin/python technical_report/draft-20261021/figures.py
Data: band-level numbers from the logged results; per-run rows from fused2/data/results/galvani-20261021.jsonl;
GraviTune re-score summary from docs/research/data/2026-10-20-gravitune-bands-rescore.json.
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
PAL = dict(blue="#0F4D92", blue2="#3775BA", red="#B64342", red2="#E9A6A1", neutral="#CFCECE", dark="#4D4D4D")
STYLE = dict(usetex=True, family="serif")
EXTRA = {"axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False}

OURS_BANDS = {"broadband": -0.830, "29_166": -0.848, "supernova": -0.989, "post_merger": -0.991,
              "narrow_post_merger": -1.072, "continuous_1": -0.807, "continuous_2": -0.952, "continuous_3": -1.075,
              "continuous_4": -1.076, "continuous_5": -1.054, "continuous_6": -1.042, "continuous_7": -1.066,
              "continuous_8": -1.089, "continuous_9": -1.081, "continuous_10": -1.123, "166_954": -0.962,
              "954_5500": -0.968, "1379_2753": -1.054, "2753_4126": -1.065, "4126_5500": -1.074, "cosmology": -0.937,
              "4_8": -1.362, "5_10": -1.258, "5_29": -1.038, "5_1379": -0.596, "6_1000": -0.587}


def fig_bands():
    gt = json.load(open(ROOT / "docs/research/data/2026-10-20-gravitune-bands-rescore.json"))["bands"]
    grid = json.load(open(Path.home() / "Documents/GitHub/differometor-fast/src/differometor_fast/data/gravitune_grids.json"))["grids"]

    def gt_best(b):
        v = [gt[b]["full"]["all"]["best"]]
        vac = (gt[b].get("simplified") or {}).get("vac") or {}
        if isinstance(vac, dict) and vac.get("best") is not None:
            v.append(vac["best"])
        return min(v)

    bands = sorted(OURS_BANDS, key=lambda b: (grid[b]["lo_hz"], grid[b]["hi_hz"]))
    lab = [b.replace("continuous_", "cw").replace("narrow_post_merger", "narrow PM").replace("post_merger", "post-merger")
           .replace("_", "--") for b in bands]
    with plt.rc_context({**bundles.neurips2024(**STYLE), **EXTRA}):
        fig, ax = plt.subplots(figsize=(5.5, 2.15))
        x = np.arange(len(bands))
        for i, b in enumerate(bands):
            ax.plot([i, i], [gt_best(b), OURS_BANDS[b]], color=PAL["neutral"], lw=1.0, zorder=1)
        ax.scatter(x, [gt_best(b) for b in bands], marker="s", s=10, color=PAL["red"], label="GraviTune best (re-scored)", zorder=2)
        ax.scatter(x, [OURS_BANDS[b] for b in bands], marker="o", s=12, color=PAL["blue"], label="ours, best (2 h)", zorder=3)
        ax.axhline(0, color=PAL["dark"], lw=0.5)
        ax.set_xticks(x, lab, rotation=55, ha="right", rotation_mode="anchor", fontsize=7.5)
        ax.set_ylabel("loss (lower is better)")
        ax.set_xlim(-0.6, len(bands) - 0.4)
        ax.legend(loc="upper right", ncol=2, fontsize=7.5)
        fig.savefig(OUT / "fig_bands.pdf")
        plt.close(fig)


def run_rows():
    rows = [json.loads(l) for l in open(ROOT / ".journal/day-review-20261011/fused2/data/results/galvani-20261021.jsonl")]
    arms = defaultdict(dict)
    for r in rows:
        m = re.search(r"/(t1A|t1B8|t1B|t1C)-(29_166|supernova|post_merger)-c(\d+)/", r["path"])
        if m and r.get("status") == "success" and r.get("best") is not None:
            arms[(m.group(1), m.group(2))][int(m.group(3))] = r["best"]
    return arms


def fig_speed_transfer():
    with plt.rc_context({**bundles.neurips2024(**STYLE), **EXTRA}):
        fig, (a, b) = plt.subplots(1, 2, figsize=(5.5, 2.45), gridspec_kw=dict(width_ratios=[1.0, 1.35]))
        # (a) same method, more evaluations: Round 3 topologies, official optimizer seeds, H100, mean loss
        names = ["S2fT\nreference", "S2fT\nfast", "S2fTX\nfast", "S2fT 8 h\nfast"]
        vals = [-0.419, -0.497, -0.551, -0.586]
        evals = ["0.2M", "0.9M", "2.7M", "1.9M"]
        a.bar(range(4), vals, color=[PAL["neutral"], PAL["blue2"], PAL["blue"], PAL["blue"]], width=0.72,
              edgecolor="white", lw=0.8)
        for i, (v, e) in enumerate(zip(vals, evals)):
            a.text(i, v - 0.015, f"{v:.3f}\n{e}", ha="center", va="top", fontsize=7.5, color=PAL["dark"])
        a.set_xticks(range(4), names, fontsize=7.5)
        a.set_ylabel("mean loss, 10 R3 cases")
        a.set_ylim(-0.78, 0)
        a.set_title("(a) same method, faster simulator", fontsize=8.5)
        # (b) band transfer: donors vs controls, 10 R3 topologies per band
        arms = run_rows()
        order = [("t1A", "donors, 2 h", PAL["blue"]), ("t1C", "shuffled donors, 2 h", PAL["red2"]),
                 ("t1B8", "no donors, 8 h", PAL["red"]), ("t1B", "no donors, 2 h", PAL["neutral"])]
        bands = [("29_166", "29--166 Hz"), ("supernova", "supernova"), ("post_merger", "post-merger")]
        w = 0.19
        rng = np.random.default_rng(0)
        for j, (arm, lab, col) in enumerate(order):
            for i, (band, _) in enumerate(bands):
                v = np.array(list(arms.get((arm, band), {}).values()))
                if not len(v):
                    continue
                c = i + (j - 1.5) * w
                b.scatter(c + rng.uniform(-0.05, 0.05, len(v)), v, s=8, color=col, alpha=0.9, lw=0,
                          label=lab if i == 0 else None, zorder=2)
                b.plot([c - 0.08, c + 0.08], [np.median(v)] * 2, color=PAL["dark"], lw=1.0, zorder=3)
        b.axhline(0, color=PAL["dark"], lw=0.5)
        b.set_xticks(range(3), [l for _, l in bands], fontsize=8)
        b.set_ylabel("loss per run (lower is better)")
        b.set_title("(b) transfer across bands", fontsize=8.5)
        b.set_ylim(-1.08, 0.8)
        b.legend(loc="upper center", ncol=2, fontsize=7, handletextpad=0.2, columnspacing=0.8, markerscale=1.6)
        fig.savefig(OUT / "fig_speed_transfer.pdf")
        plt.close(fig)


if __name__ == "__main__":
    fig_bands()
    fig_speed_transfer()
    print("figures written to", OUT)
