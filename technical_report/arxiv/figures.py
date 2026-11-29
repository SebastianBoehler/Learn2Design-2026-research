"""Data and paired statistics behind the arXiv report figures, read from frozen raw only.

    python3 figures.py          # prints the statistics quoted in main.tex
    python3 paperfigs.py        # renders the figures (poster look) into figs/*.pdf

Sources (D = .journal/day-review-20261011/fused2/data):
* D/official-round4: organizers' final-round release (upstream f071e0b2): checkpoint means and per-run 4 h scores.
* D/r4-dff-20261029/r4fr3dff-c*/result.json: submitted method on the fast solver, Round-4 topologies and seeds, H100, 4 h.
* D/gs1-20261128/readout.json ("leonardo-r4", 1800 s): ctl30 (submitted method rerun on its own 30-min schedule)
  and rep2-long-30 (coarse-first method), fast solver, Leonardo A100.
* D/gs1-20261128/readout-galvani-g.json ("galvani-g-r4", 14400 s): ctl (submitted method rerun, 4 h schedule) and
  rep2-long-4h (coarse-first method), fast solver, Galvani A100.
* D/hx3-20261128 via lab/hx3/selection.py curves()/at(): held-out topologies (fresh set 3), 30 min, Leonardo.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT)]
D = ROOT / ".journal/day-review-20261011/fused2/data"
LEADERS = ["seament", "asuka", "wzyfromhust"]


def boot(d, n=4000, seed=20261128):
    """Paired percentile bootstrap of the mean, as in the frozen readouts."""
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(seed).integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def official():
    """checkpoint means {participant: [(minute, mean)]} and per-run 4 h scores {participant: [10 values]}"""
    means, runs = {}, {}
    for r in csv.DictReader(open(D / "official-round4/checkpoint_summary.csv")):
        if r["mean_best_feasible_loss"]:
            means.setdefault(r["participant_id"], []).append((int(r["elapsed_minutes"]), float(r["mean_best_feasible_loss"])))
    for r in csv.DictReader(open(D / "official-round4/runs.csv")):
        if r["participant_id"] in LEADERS + ["s_boehler"]:
            runs.setdefault(r["participant_id"], {})[int(r["run_number"])] = float(r["score_loss"])
    return ({k: sorted(v) for k, v in means.items()},
            {k: [v[i] for i in sorted(v)] for k, v in runs.items()})


def fast_r4():
    return [json.load(open(D / f"r4-dff-20261029/r4fr3dff-c{c}/result.json"))["best"] for c in range(1, 11)]


def coarse_sets():
    """{panel: (submitted rerun, coarse-first)} per topology, paired by topology and seed"""
    r4 = json.load(open(D / "gs1-20261128/readout.json"))["leonardo-r4"]["1800"]
    g4 = json.load(open(D / "gs1-20261128/readout-galvani-g.json"))["galvani-g-r4"]["14400"]
    from lab.hx3 import selection as S
    cases, cur = S.curves()
    held = {k: [S.at(cur[c][k], 1800) for c in cases] for k in ("ctl", "rep2-long")}
    return {"r4_30": (r4["ctl30"]["values"], r4["rep2-long-30"]["values"]),
            "held_30": (held["ctl"], held["rep2-long"]),
            "r4_4h": (g4["ctl"]["values"], g4["rep2-long-4h"]["values"])}


def main():
    means, runs = official()
    sub, fs = np.array(runs["s_boehler"]), np.array(fast_r4())
    mu, lo, hi = boot(fs - sub)
    print(f"faster solver, Round 4: {sub.mean():.3f} -> {fs.mean():.3f}, delta {mu:+.3f} "
          f"(CI {lo:+.3f} to {hi:+.3f}), {(fs < sub).sum()}/10 deeper")
    om = {k: dict(v) for k, v in means.items()}
    print(f"gap at 60 min: ours {om['s_boehler'][60]:+.3f}, seament {om['seament'][60]:+.3f}")
    for name, (ctl, cf) in coarse_sets().items():
        ctl, cf = np.asarray(ctl), np.asarray(cf)
        mu, lo, hi = boot(cf - ctl)
        print(f"coarse-first - rerun, {name}: {ctl.mean():+.3f} -> {cf.mean():+.3f}, {mu:+.3f} "
              f"(CI {lo:+.3f} to {hi:+.3f}), {(cf < ctl).sum()}/{len(cf)} deeper")


if __name__ == "__main__":
    main()
