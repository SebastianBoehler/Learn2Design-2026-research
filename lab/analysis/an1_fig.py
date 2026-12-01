"""AN1 talk figures (docs/publications/pubstyle.py look: white, ink, accent #A51E37 for ours, blues for comparisons).

    .venv/bin/python -m lab.analysis.an1_fig DIR [CASE]
DIR holds freq.json, shape.json, map.json (from an1_freq, an1_shape, an1_map); writes fig-*.pdf/png there.
"""
import json
import sys
from pathlib import Path

import numpy as np

from lab.agentkit import paths as P

sys.path.insert(0, str(P.ROOT / "docs/publications"))
import pubstyle as S  # noqa: E402

ARMS = {"base-leo": ("BASE (Leonardo)", S.BLUE), "base-fer": ("BASE (Ferranti)", S.BLUE2),
        "split": ("split", S.ACC), "b10x": ("b10x", S.ACC_PALE)}


def _save(fig, d, name):
    for ext in ("pdf", "png"):
        fig.savefig(Path(d) / f"{name}.{ext}")


def fig_spectrum(d):
    import matplotlib.pyplot as plt
    fr, sh = json.loads((Path(d) / "freq.json").read_text()), json.loads((Path(d) / "shape.json").read_text())
    hz = np.array(fr["hz"])
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.4), gridspec_kw=dict(width_ratios=[1.6, 1]))
    for key, col, lab in (("slope", S.ACC, "deeper vs shallower endpoint, same topology"),
                          ("valley", S.BLUE, "best of deepest valley vs best of second valley")):
        p = fr["profiles"][key]
        a.fill_between(hz, p["lo"], p["hi"], color=col, alpha=0.18, lw=0)
        a.plot(hz, p["mean"], color=col, label=f"{lab} ({p['n']} topologies)")
    a.axhline(1, color=S.G2, lw=0.8, ls="--")
    a.text(5200, 1.0, "even\nspread", color=S.G2, va="center", fontsize=8)
    for x in (114, 780):
        a.axvline(x, color=S.G4, lw=0.6)
    a.set_xscale("log")
    a.set_xlabel("frequency (Hz)")
    a.set_ylabel("change in log sensitivity\nper unit of total gain")
    a.legend(loc="upper left", fontsize=8)
    a.set_title("Where deeper designs gain", loc="left")
    tr = sh["transfer"]
    names = [t["name"] for t in tr]
    y = np.arange(len(tr))[::-1]
    for yi, t in zip(y, tr):
        b.plot([t["null"][0], t["null"][2]], [yi, yi], color=S.G3, lw=5, solid_capstyle="butt")
        b.plot(t["rho"], yi, "o", color=S.ACC, ms=6)
    b.set_yticks(y)
    b.set_yticklabels([f"{n} ({t['topologies']})" for n, t in zip(names, tr)], fontsize=8)
    b.axvline(0, color=S.G2, lw=0.6)
    b.set_xlim(-0.3, 0.8)
    b.set_xlabel("rank correlation: own gap to best\nvs gap of 5 nearest spectra from other topologies")
    b.set_title("Spectral shape predicts depth across topologies", loc="left")
    b.set_ylim(-0.6, len(tr) - 0.2)
    b.text(-0.28, len(tr) - 0.55, "grey bar: same test with depths shuffled within topology (95 %)", color=S.G2,
           fontsize=7.5)
    fig.tight_layout()
    _save(fig, d, "fig-spectrum")


def fig_map(d, case):
    import matplotlib.pyplot as plt
    M = {r["case"]: r for r in json.loads((Path(d) / "map.json").read_text())}[case]
    rows = M["rows"]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
    lo = min(r["loss"] for r in rows if r["kind"] in ("endpoint", "final"))
    for ax, rep, title in ((axes[0], "share", "power-route map (valley metric)"),
                           (axes[1], "physics", "parameter map (PCA, physics coordinates)")):
        ep = [r for r in rows if r["kind"] == "endpoint" and not np.isnan(r[rep][0])]
        gap = np.array([r["loss"] - lo for r in ep])
        xy = np.array([r[rep] for r in ep])
        sc = ax.scatter(xy[:, 0], xy[:, 1], c=np.minimum(gap, 0.4), cmap="Greys_r", vmin=0, vmax=0.55, s=16,
                        lw=0.3, edgecolors=S.G3, zorder=1)
        for arm, (lab, col) in ARMS.items():
            tr = sorted([r for r in rows if r["arm"] == arm and r["kind"] in ("traj", "final")
                         and not np.isnan(r[rep][0])], key=lambda r: r["t"])
            if not tr:
                continue
            p = np.array([r[rep] for r in tr])
            ax.plot(p[:, 0], p[:, 1], "-", color=col, lw=1.2, alpha=0.9, zorder=3)
            ax.plot(p[:-1, 0], p[:-1, 1], "o", color=col, ms=3, zorder=3)
            ax.plot(p[-1, 0], p[-1, 1], "*", color=col, ms=12, mec="white", mew=0.6, zorder=4,
                    label=f"{lab}: {tr[-1]['loss']:.3f}")
            cm = np.array([r[rep] for r in rows if r["arm"] == arm and r["kind"] == "commit"
                           and not np.isnan(r[rep][0])])
            if len(cm):
                ax.plot(cm[:, 0], cm[:, 1], "s", mfc="none", mec=col, ms=6, mew=0.9, zorder=2)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, loc="left")
        for s in ("left", "bottom"):
            ax.spines[s].set_color(S.G3)
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.08, -0.02), ncol=4, fontsize=8,
                   title="four-hour runs, same seed (star = endpoint, final loss)", title_fontsize=8)
    cb = fig.colorbar(sc, ax=axes, fraction=0.025, pad=0.01)
    cb.set_label("endpoint gap to best known (other runs)")
    fig.suptitle(f"{case}: grey dots = endpoints of all earlier runs; lines = best design at 5, 10, 15, 30, 45, "
                 "60, 90, 120, 180, 240 min; squares = rows kept at the commit", x=0.01, ha="left", fontsize=8,
                 color=S.G1)
    _save(fig, d, f"fig-map-{case}")


def fig_timeline(d):
    import matplotlib.pyplot as plt
    M = json.loads((Path(d) / "map.json").read_text())
    tl = [x for r in M for x in r["timeline"] if x.get("t") is not None]
    ts = sorted({x["t"] for x in tl})
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    groups = (("BASE", ("base-leo", "base-fer"), S.BLUE), ("split", ("split",), S.ACC), ("b10x", ("b10x",), S.G1))
    for name, arms, col in groups:
        for key, ls in (("in_final", "-"), ("in_deepest", ":")):
            f = [np.mean([x[key] for x in tl if x["arm"] in arms and x["t"] == t]) if
                 any(x["arm"] in arms and x["t"] == t for x in tl) else np.nan for t in ts]
            ax.plot(np.array(ts) / 60, f, ls, color=col, marker="o" if ls == "-" else None, ms=3,
                    label=f"{name}: {'in its final valley' if key == 'in_final' else 'in deepest known valley'}")
    ax.set_xscale("log")
    ax.set_xticks([5, 15, 30, 60, 120, 240])
    ax.set_xticklabels(["5", "15", "30", "60", "120", "240"])
    ax.set_xlabel("minutes")
    ax.set_ylabel("share of runs (10 cases)")
    ax.set_ylim(-0.03, 1.03)
    ax.legend(fontsize=7, loc="lower right")
    ax.set_title("When is the final valley already chosen?", loc="left")
    ax.text(62, 0.02, "BASE has no full-fidelity design before ~50 min", color=S.G2, fontsize=7.5)
    _save(fig, d, "fig-timeline")


if __name__ == "__main__":
    S.use(10)
    d = sys.argv[1]
    if (Path(d) / "freq.json").exists() and (Path(d) / "shape.json").exists():
        fig_spectrum(d)
    if (Path(d) / "map.json").exists():
        fig_timeline(d)
        for c in sys.argv[2:]:
            fig_map(d, c)
