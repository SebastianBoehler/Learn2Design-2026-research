"""Writes story.json for the explainer page from the same frozen inputs as the technical report figures.

Run from the repo root (needs the figure venv, since it reuses figures.py loaders):
    .venv-fig/bin/python docs/explainer/story/build_data.py

Sources: technical_report/submission-20261104/figures.py (r3_s2ft_reference.json, FAST_S2FT, FAST_S2FTX, PANEL7, band
runs, verified band designs, GraviTune re-score) and competition_data/round3/leaderboard.csv (other teams by rank only).
EMBARGO: the 'after' block holds post-competition results; keep the page private until the report is public.
"""
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "technical_report/submission-20261104"
spec = importlib.util.spec_from_file_location("figures", REPORT / "figures.py")
fig = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fig)


def anytime(curve, grid):
    """Best loss seen up to each grid time (same reduction as report Fig. 2a)."""
    t = np.array([p[0] for p in curve])
    v = np.array([p[1] for p in curve])
    return [round(float(v[t <= g].min()), 4) if (t <= g).any() else None for g in grid]


def r3_block():
    ref = json.load(open(REPORT / "r3_s2ft_reference.json"))
    grid = np.linspace(0, 4 * 3600, 241)
    cases = {int(c): r for c, r in ref.items()}
    return {"t_min": [round(g / 60, 1) for g in grid],
            "cases": {c: {"best": round(cases[c]["best"], 4), "y": anytime(cases[c]["curve"], grid)}
                      for c in sorted(cases)}}


def leaderboard():
    rows = list(csv.DictReader(open(ROOT / "competition_data/round3/leaderboard.csv")))
    return [{"rank": int(r["rank"]), "loss": round(float(r["mean_feasible_loss"]), 4),
             "ours": r["participant_id"] == "s_boehler"} for r in rows]


def bands():
    gt = json.load(open(ROOT / "docs/research/data/2026-10-20-gravitune-bands-rescore.json"))["bands"]
    grid = json.load(open(Path.home() / "Documents/GitHub/differometor-fast/src/differometor_fast/data/"
                          "gravitune_grids.json"))["grids"]
    ours = fig.verified_bands()

    def gt_best(b):  # as fig_bands: full re-score, pruned designs vacuum-corrected
        v = [gt[b]["full"]["all"]["best"]]
        vac = (gt[b].get("simplified") or {}).get("vac") or {}
        if isinstance(vac, dict) and vac.get("best") is not None:
            v.append(vac["best"])
        return min(v)

    order = sorted(ours, key=lambda b: (grid[b]["lo_hz"], grid[b]["hi_hz"]))
    return [{"band": b, "lo": grid[b]["lo_hz"], "hi": grid[b]["hi_hz"], "ours": round(ours[b], 4),
             "gt": round(gt_best(b), 4)} for b in order]


def transfer():
    arms = fig.run_rows()
    names = {"t1A": "broadband donors", "t1C": "shuffled donors", "t1B": "no donors"}
    return {band: {names[a]: [round(v, 4) for _, v in sorted(arms.get((a, band), {}).items())] for a in names}
            for band in ("29_166", "supernova", "post_merger")}


def main():
    ref = {int(c): r["best"] for c, r in json.load(open(REPORT / "r3_s2ft_reference.json")).items()}
    out = {
        "r3": r3_block(),
        "leaderboard": leaderboard(),
        "panel7": [{"topology": t, "incumbent": a, "library": b} for t, (a, b) in fig.PANEL7.items()],
        "after": {
            "solver": [{"case": c, "reference": round(ref[c], 4), "fast": fig.FAST_S2FT[c], "fused": fig.FAST_S2FTX[c]}
                       for c in range(1, 11)],
            "bands": bands(),
            "transfer": transfer(),
        },
    }
    path = Path(__file__).with_name("story.json")
    path.write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote {path} ({path.stat().st_size / 1024:.0f} kB)")


if __name__ == "__main__":
    main()
