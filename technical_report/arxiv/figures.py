"""Figures and paired statistics for the arXiv report, read from frozen raw only.

    ../../.venv/bin/python figures.py          # writes fig_result.pdf, fig_coarse.pdf, prints the statistics

Sources (D = .journal/day-review-20261011/fused2/data):
* D/official-round4: organizers' final-round release (upstream f071e0b2), checkpoint means and our ten run scores.
* D/r4-dff-20261029/r4fr3dff-c*/result.json: submitted method on the fast solver, Round-4 topologies and seeds, H100, 4 h.
* D/gs1-20261128/readout.json ("leonardo-r4", 1800 s): ctl30 (submitted method rerun on its own 30-min schedule)
  and rep2-long-30 (coarse-first method), fast solver, Leonardo A100.
* D/hx3-20261128 via lab/hx3/selection.py curves()/at()/boot(): held-out topologies (fresh set 3), 30 min, Leonardo.
Style: docs/publications/pubstyle.py (same palette as the poster).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "docs/publications"), str(ROOT)]
import pubstyle  # noqa: E402

D = ROOT / ".journal/day-review-20261011/fused2/data"
LEADERS = [("seament", "1st", pubstyle.BLUE, "-"), ("asuka", "2nd", pubstyle.BLUE2, "--"),
           ("wzyfromhust", "3rd", pubstyle.BLUE2, "-")]


def boot(d, n=4000, seed=20261128):
    """Paired percentile bootstrap of the mean, as in the frozen readouts."""
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(seed).integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def official():
    means = {}
    for r in csv.DictReader(open(D / "official-round4/checkpoint_summary.csv")):
        if not r["mean_best_feasible_loss"]:
            continue
        means.setdefault(r["participant_id"], []).append((int(r["elapsed_minutes"]), float(r["mean_best_feasible_loss"])))
    ours = {int(r["run_number"]): float(r["score_loss"]) for r in csv.DictReader(open(D / "official-round4/s_boehler/runs.csv"))}
    return means, ours


def fast_r4():
    return {c: json.load(open(D / f"r4-dff-20261029/r4fr3dff-c{c}/result.json"))["best"] for c in range(1, 11)}


def coarse_sets():
    r4 = json.load(open(D / "gs1-20261128/readout.json"))["leonardo-r4"]["1800"]
    from lab.hx3 import selection as S
    cases, cur = S.curves()
    held = {k: [S.at(cur[c][k], 1800) for c in cases] for k in ("ctl", "rep2-long")}
    return {"Round-4 topologies": (r4["ctl30"]["values"], r4["rep2-long-30"]["values"]),
            "held-out topologies": (held["ctl"], held["rep2-long"])}


def stretch(m):  # first hour stretched, as on the poster
    m = np.asarray(m, float)
    return np.where(m <= 60, m, 60 + (m - 60) * 0.27)


def fig_result(plt, means, ours, fast):
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.3, 2.2), gridspec_kw={"width_ratios": [1.25, 1]})
    a.axvspan(0, 60, color=pubstyle.G4, lw=0, zorder=0)
    a.axhline(0, color=pubstyle.G3, lw=0.6, ls=":")
    for pid, place, col, ls in LEADERS:
        m, v = zip(*sorted(means[pid]))
        a.plot(stretch(m), v, color=col, ls=ls, lw=0.9, marker="o", ms=2, label=f"{pid} ({place})")
    m, v = zip(*sorted(means["s_boehler"]))
    a.plot(stretch(m), v, color=pubstyle.ACC, lw=1.6, marker="o", ms=3, label="ours (13th)", zorder=5)
    ticks = [15, 30, 60, 120, 180, 240]
    a.set_xticks(stretch(ticks), [str(t) for t in ticks])
    a.set_xlim(0, stretch(250))
    a.set_xlabel("minutes (first hour stretched)")
    a.set_ylabel("mean best feasible loss")
    a.set_ylim(0.5, -1.02)
    a.legend(loc="lower right", handlelength=1.6, fontsize=6.5, ncol=2, columnspacing=0.8)
    a.set_title("(a) official checkpoints, Round 4", loc="left")

    sub = np.array([ours[c] for c in range(1, 11)])
    fs = np.array([fast[c] for c in range(1, 11)])
    mu, lo, hi = boot(fs - sub)
    first = dict(means["seament"])[240]
    labels = ["submitted (official)", "submitted, faster solver", "1st place (official)"]
    vals = [sub.mean(), fs.mean(), first]
    cols = [pubstyle.ACC_LIGHT, pubstyle.ACC, pubstyle.BLUE]
    b.barh([2, 1, 0], vals, color=cols, height=0.55)
    b.errorbar([fs.mean()], [1], xerr=[[fs.mean() - sub.mean() - lo], [sub.mean() + hi - fs.mean()]],
               color=pubstyle.INK, lw=0.8, capsize=2)
    for y, v, end in zip([2, 1, 0], vals, [sub.mean(), sub.mean() + lo, first]):
        b.text(end - 0.03, y, f"{v:.3f}".replace("-", "−"), va="center", ha="left", fontsize=7, color=pubstyle.INK)
    b.set_yticks([2, 1, 0], labels)
    b.set_xlim(0, -1.2)
    b.set_xticks([0, -0.4, -0.8], ["0", "−0.4", "−0.8"])
    b.set_xlabel("mean loss at 4 h, H100 (deeper $\\rightarrow$)")
    b.set_title("(b) the faster solver closes a quarter of the gap", loc="left")
    fig.tight_layout(w_pad=1.2)
    fig.savefig(HERE / "fig_result.pdf")
    plt.close(fig)
    return mu, lo, hi, int((fs < sub).sum())


def fig_coarse(plt, sets):
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.2), sharey=True)
    stats = {}
    for a, (name, (ctl, cf)) in zip(axes, sets.items()):
        ctl, cf = np.asarray(ctl), np.asarray(cf)
        for y0, y1 in zip(ctl, cf):
            a.plot([0, 1], [y0, y1], color=pubstyle.G3, lw=0.7, zorder=1)
        a.scatter(np.zeros(len(ctl)), ctl, s=9, color=pubstyle.G2, zorder=2)
        a.scatter(np.ones(len(cf)), cf, s=9, color=pubstyle.ACC, zorder=2)
        for x, v, c in [(0, ctl.mean(), pubstyle.INK), (1, cf.mean(), pubstyle.ACC)]:
            a.plot([x - 0.12, x + 0.12], [v, v], color=c, lw=1.8, zorder=3)
            a.text(x + (0.16 if x else -0.16), v, f"{v:.2f}".replace("-", "−"), va="center",
                   ha="left" if x else "right", fontsize=7, color=c)
        mu, lo, hi = boot(cf - ctl)
        stats[name] = (mu, lo, hi, int((cf < ctl).sum()), len(cf))
        a.set_xticks([0, 1], ["submitted method,\nrerun", "coarse-first\nmethod"])
        a.set_xlim(-0.6, 1.6)
        a.set_title(f"{name}, 30 min", loc="left")
    axes[0].set_ylabel("best feasible loss (fast solver, A100)")
    axes[0].invert_yaxis()
    fig.tight_layout(w_pad=1.0)
    fig.savefig(HERE / "fig_coarse.pdf")
    plt.close(fig)
    return stats


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pubstyle.use(8)
    means, ours = official()
    fast = fast_r4()
    mu, lo, hi, wins = fig_result(plt, means, ours, fast)
    print(f"faster solver, Round 4: {np.mean(list(ours.values())):.3f} -> {np.mean(list(fast.values())):.3f}, "
          f"delta {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), {wins}/10 deeper")
    om = {k: dict(v) for k, v in means.items()}
    print(f"gap at 60 min: ours {om['s_boehler'][60]:+.3f}, seament {om['seament'][60]:+.3f}")
    for name, (mu, lo, hi, w, n) in fig_coarse(plt, coarse_sets()).items():
        print(f"coarse-first - rerun, {name}, 30 min: {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), {w}/{n} deeper")


if __name__ == "__main__":
    main()
