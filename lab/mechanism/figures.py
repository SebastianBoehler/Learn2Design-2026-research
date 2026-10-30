"""Figures for docs/research/2026-10-20-mechanism-analysis.md from metrics.json + run outputs.

    .venv/bin/python -m lab.mechanism.figures --metrics D/metrics.json --dirs D/broadband D/t1 \
        --out docs/research/mechanism-20261020
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402

from lab.mechanism.bound import C_LIGHT, HBAR, W0, cell_widths, stored_energy  # noqa: E402
from lab.mechanism.metrics import load  # noqa: E402

ARM_COLOR = {
    "R3": "#1f4e79",
    "fac1": "#2e75b6",
    "t1A": "#c55a11",
    "t2A": "#f4b183",
    "t1B": "#7f7f7f",
    "t1B8": "#404040",
    "t1C": "#70ad47",
}
ARM_LABEL = {
    "R3": "broadband R3",
    "fac1": "broadband factory",
    "t1A": "band, donors (A)",
    "t2A": "band sweep, donors",
    "t1B": "band, no donors 2 h (B)",
    "t1B8": "band, no donors 8 h (B8)",
    "t1C": "band, shuffled donors (C)",
}


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.25, lw=0.5)


def fig_floor(designs, out):
    """Loss vs passive coherent floor (Mizuno, from stored energy)."""
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for arm in ARM_COLOR:
        d = [r for r in designs if r["arm"] == arm]
        if not d:
            continue
        ax[0].scatter(
            [r["energy_MWkm"] for r in d],
            [r["loss"] for r in d],
            s=18,
            c=ARM_COLOR[arm],
            label=ARM_LABEL[arm],
            alpha=0.85,
        )
        ax[1].scatter([r["coherent_floor"] for r in d], [r["loss"] for r in d], s=18, c=ARM_COLOR[arm], alpha=0.85)
    ax[0].set_xscale("log")
    ax[0].set_xlabel("stored energy  Σ P·L  [MW·km]")
    ax[0].set_ylabel("loss")
    lim = [min(r["coherent_floor"] for r in designs) - 0.1, max(r["coherent_floor"] for r in designs) + 0.1]
    ax[1].plot(lim, lim, "k--", lw=0.8, label="loss = passive coherent floor")
    ax[1].set_xlabel("passive coherent floor for that energy")
    ax[1].set_ylabel("loss")
    ax[0].legend(fontsize=7, frameon=False)
    ax[1].legend(fontsize=7, frameon=False)
    for a in ax:
        _style(a)
    fig.tight_layout()
    fig.savefig(out / "floor.png", dpi=150)
    plt.close(fig)


def fig_spectra(summ, ids, out):
    """Noise budget (quantum / amplitude / frequency) and the mechanics split (rigid masses)."""
    fig, axes = plt.subplots(2, len(ids), figsize=(3.6 * len(ids), 6.2), sharey="row")
    for k, i in enumerate(ids):
        s = summ[i]
        a = np.load(s["_npz"])
        f = a["freqs"]
        keep = list(a["keep"])
        lab = [(r["op"], r["target"]) for r in s["ablations"]]
        rg = keep.index(lab.index(("rigid", "ALL")))
        ax = axes[0, k]
        ax.semilogx(f, a["total"][0], "k", lw=2, label="total")
        ax.semilogx(f, a["q"][0], "C0--", label="quantum")
        ax.semilogx(f, a["a"][0], "C1", label="laser amplitude")
        ax.semilogx(f, a["f"][0], "C2", label="laser frequency")
        e = stored_energy(s["spaces"], np.asarray(a["port_power"][0], float))
        psd = len(f) * cell_widths(f) / (W0 * e / (2 * HBAR * C_LIGHT))
        ax.semilogx(f, 0.5 * np.log10(psd / a["target"] ** 2), "C3:", label="passive coherent optimum")
        ax.axhline(0, color="grey", lw=0.6)
        ax.set_title(f"{i}\nloss {s['loss']:+.3f}", fontsize=8)
        ax2 = axes[1, k]
        ax2.semilogx(f, np.log10(a["signal"][0] / a["signal"][rg]), "C4", label="signal gain (free / rigid)")
        ax2.semilogx(f, np.log10(a["qnoise"][0] / a["qnoise"][rg]), "C5", label="quantum-noise gain")
        ax2.semilogx(
            f,
            np.log10(a["signal"][0] / a["signal"][rg]) - np.log10(a["qnoise"][0] / a["qnoise"][rg]),
            "k",
            lw=1.5,
            label="SNR gain",
        )
        ax2.set_xlabel("frequency [Hz]")
        for x in (ax, ax2):
            _style(x)
            x.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[0, 0].set_ylabel("log10(ASD / Voyager)")
    axes[1, 0].set_ylabel("log10 ratio, free vs rigid masses")
    axes[0, 0].legend(fontsize=6, frameon=False)
    axes[1, 0].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fig.savefig(out / "spectra.png", dpi=150)
    plt.close(fig)


def fig_power(summ, out):
    """Every optical component: carrier power vs mass, coloured by loss increase when made transparent."""
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for k, deep in enumerate((True, False)):
        P, M, D = [], [], []
        for s in summ.values():
            if (s["arm"] in ("R3", "fac1", "t1A", "t2A")) != deep:
                continue
            d = {r["target"]: r["loss"] - s["loss"] for r in s["ablations"] if r["op"] == "transparent"}
            for c in s["components"]:
                if c["kind"] != "dbs" and c["mass"] is not None:
                    P.append(max(c["power"], 1e-3))
                    M.append(c["mass"])
                    D.append(d.get(c["name"], 0.0))
        sc = ax[k].scatter(M, P, c=np.clip(D, 0, 2), cmap="viridis", s=8, alpha=0.8)
        ax[k].set_xscale("log")
        ax[k].set_yscale("log")
        ax[k].axhline(3.5e6, color="r", lw=0.8)
        ax[k].text(0.012, 4.2e6, "3.5 MW hard-side cap", fontsize=7, color="r")
        ax[k].set_xlabel("mirror mass [kg]")
        ax[k].set_ylabel("max port carrier power [W]")
        ax[k].set_title("deep (R3, factory, band A)" if deep else "controls (B, B8, C)", fontsize=9)
        _style(ax[k])
    fig.colorbar(sc, ax=ax, label="loss increase when transparent (clipped at 2)")
    fig.savefig(out / "power_map.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_arms(designs, out):
    """Motif features by arm: energy, arms, mechanically active masses, rigid-mass loss increase."""
    arms = [a for a in ("R3", "fac1", "t1A", "t2A", "t1B", "t1B8", "t1C") if any(r["arm"] == a for r in designs)]
    feats = [
        ("energy_MWkm", "stored energy [MW·km]"),
        ("n_arms", "km arms carrying ≥0.1 MW"),
        ("gap", "loss − passive coherent floor"),
        ("d_rigid_light", "Δloss, masses < 1 kg rigid"),
        ("d_rigid_heavy", "Δloss, masses ≥ 1 kg rigid"),
        ("n_active", "active components (Δ > 0.05)"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    for ax, (k, t) in zip(axes.flat, feats):
        data = [[r[k] for r in designs if r["arm"] == a] for a in arms]
        ax.boxplot(data, showfliers=False)
        for j, v in enumerate(data):
            ax.scatter(
                np.full(len(v), j + 1) + np.random.default_rng(j).uniform(-0.15, 0.15, len(v)),
                v,
                s=8,
                c=ARM_COLOR[arms[j]],
                alpha=0.8,
                zorder=3,
            )
        ax.set_xticks(range(1, len(arms) + 1), arms, fontsize=8)
        ax.set_title(t, fontsize=9)
        _style(ax)
    fig.tight_layout()
    fig.savefig(out / "motif_features.png", dpi=150)
    plt.close(fig)


def fig_transfer(transfer, out):
    rows = [r for r in transfer if r["arm"] in ("t1A", "t2A")]
    if not rows:
        return
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    keys = [
        ("frac_moved_tuning_deg", "tunings >0.01°"),
        ("frac_moved_refl_decades", "reflectivities >0.1 dec"),
        ("frac_moved_length_decades", "lengths >2 %"),
        ("frac_moved_mass_decades", "masses >12 %"),
        ("jaccard_active", "active-set overlap"),
        ("jaccard_hot", "hot-set overlap (>0.1 MW)"),
    ]
    data = [[r[k] for r in rows if r[k] is not None] for k, _ in keys]
    ax[0].boxplot(data, showfliers=False)
    for j, v in enumerate(data):
        ax[0].scatter(np.full(len(v), j + 1) + np.random.default_rng(j).uniform(-0.15, 0.15, len(v)), v, s=8, zorder=3)
    ax[0].set_xticks(range(1, len(keys) + 1), [t for _, t in keys], rotation=30, ha="right", fontsize=8)
    ax[0].set_title("band design vs broadband design, same topology", fontsize=9)
    _style(ax[0])
    labels = ["broadband_as_is"] + [f"band_with_bb_{c}" for c in ("tuning", "reflectivity", "length", "mass", "source")]
    vals = [
        [e["loss"] - r["loss"] for r in rows if r["arm"] == "t1A" for e in r["extras"] if e["label"] == lab]
        for lab in labels
    ]
    ax[1].boxplot([np.clip(v, -1, 6) for v in vals], showfliers=False)
    for j, v in enumerate(vals):
        ax[1].scatter(
            np.full(len(v), j + 1) + np.random.default_rng(j).uniform(-0.15, 0.15, len(v)),
            np.clip(v, -1, 6),
            s=8,
            zorder=3,
        )
    ax[1].set_xticks(
        range(1, len(labels) + 1),
        ["broadband design\nas is", "bb tunings", "bb reflectivities", "bb lengths", "bb masses", "bb sources"],
        fontsize=7,
    )
    ax[1].set_ylabel("Δloss on the band grid vs band design (clipped at 6)")
    ax[1].set_title("band design with one parameter class from the broadband design", fontsize=9)
    _style(ax[1])
    fig.tight_layout()
    fig.savefig(out / "transfer.png", dpi=150)
    plt.close(fig)


def fig_cases(designs, cases, out):
    """Band-resolved use of light vs heavy mechanics, and light-mass / laser-power scans of case designs."""
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    bands = ["29_166", "supernova", "broadband", "post_merger", "narrow_post_merger"]
    deep = [r for r in designs if r["arm"] in ("R3", "fac1", "t1A", "t2A")]
    for k, (key, lab) in enumerate(
        (("d_rigid_light", "masses < 1 kg rigid"), ("d_rigid_heavy", "masses ≥ 1 kg rigid"))
    ):
        med = [np.median([r[key] for r in deep if r["band"] == b]) for b in bands]
        ax[0].bar(np.arange(len(bands)) + 0.4 * k - 0.2, med, 0.4, label=lab)
    ax[0].set_xticks(
        range(len(bands)), ["29–166 Hz", "supernova", "broadband", "post-merger", "narrow p-m"], fontsize=7
    )
    ax[0].set_ylabel("median Δloss (deep designs)")
    ax[0].legend(fontsize=7, frameon=False)
    _style(ax[0])
    for c in cases:
        lm = [(1.0, 0.0)] + [(s["factor"], s["dloss"]) for s in c["scaling"] if s["kind"] == "light_mass"]
        lm.sort()
        ax[1].plot(*zip(*lm), "o-", ms=3, label=c["id"])
        lp = [(1.0, 0.0)] + [
            (s["factor"], s["dloss"]) for s in c["scaling"] if s["kind"] == "laser" and s["factor"] < 1
        ]
        lp.sort()
        ax[2].plot(*zip(*lp), "o-", ms=3)
    ax[1].set_xscale("log")
    ax[1].set_xlabel("light-mass factor (all masses < 1 kg)")
    ax[1].set_ylabel("Δloss")
    ax[2].set_xlabel("laser power factor (all lasers)")
    ax[2].set_ylabel("Δloss")
    ax[1].legend(fontsize=6, frameon=False)
    for a in ax[1:]:
        _style(a)
    fig.tight_layout()
    fig.savefig(out / "cases.png", dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", required=True)
    ap.add_argument("--dirs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--spectra", nargs="*", default=None)
    ap.add_argument("--cases", default=None)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    m = json.loads(Path(a.metrics).read_text())
    summ = load(a.dirs)
    fig_floor(m["designs"], out)
    fig_power(summ, out)
    fig_arms(m["designs"], out)
    fig_transfer(m["transfer"], out)
    ids = a.spectra or sorted(summ, key=lambda i: summ[i]["loss"])[:3]
    fig_spectra(summ, [i for i in ids if i in summ], out)
    if a.cases:
        fig_cases(m["designs"], [json.loads(l) for l in open(a.cases) if l.strip()], out)


if __name__ == "__main__":
    main()
