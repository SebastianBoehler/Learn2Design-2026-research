"""Stability figure: unstable-mode count and fastest growth vs loss per arm, and the local-control cost.

    .venv/bin/python -m lab.stability.figures --dir .journal/day-review-20261011/fused2/data/stability-20261021 \
        --out docs/research/stability-20261021/stability.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from lab.stability.report import ARMS, load  # noqa: E402

COLORS = dict(
    R3="#1f4e9c",
    fac1="#4f86d9",
    t1A="#c0392b",
    t2A="#e67e22",
    t1B="#7f8c8d",
    t1C="#b2babb",
    **{"rob0.9": "#27ae60", "GraviTune": "#8e44ad"},
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [r for r in load(a.dir) if "error" not in r]
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    for arm in ARMS:
        rs = [r for r in rows if r["arm"] == arm]
        if not rs:
            continue
        loss = [r["loss"] for r in rs]
        ax[0].scatter(loss, [r["Z"] for r in rs], s=22, c=COLORS[arm], label=f"{arm} ({len(rs)})")
        ax[1].scatter(loss, [max((r.get("growth") or {}).get("max_growth", 0), 1e-2) for r in rs], s=22, c=COLORS[arm])
    ax[0].set(xlabel="loss (lower = deeper)", ylabel="unstable modes Z (Re s > 0.01/s)")
    ax[0].legend(fontsize=7, ncol=2)
    ax[1].set(xlabel="loss", ylabel="fastest growth rate Re s [1/s]", yscale="log")
    ax[1].axhline(2 * np.pi * 10, ls=":", c="k", lw=0.8)
    ax[1].text(ax[1].get_xlim()[0], 2 * np.pi * 10 * 1.15, " 2π·10 Hz", fontsize=7)
    cc = Path(a.dir) / "control_cost.jsonl"
    if cc.exists():
        for l in open(cc):
            r = json.loads(l)
            base = next(c["loss"] for c in r["cost"] if c["fc"] == 0)  # own re-score, not the stored value
            f = [c["fc"] for c in r["cost"] if c["fc"] > 0]
            dl = [c["loss"] - base for c in r["cost"] if c["fc"] > 0]
            ax[2].plot(f, dl, "-o", ms=3, lw=0.8, c=COLORS.get(r["arm"], "k"), alpha=0.7)
        ax[2].set(
            xscale="log",
            xlabel="local loop bandwidth f_c on every mass [Hz]",
            ylabel="loss increase vs. free masses",
            title="sensitivity cost of local control",
        )
    for x in ax:
        x.grid(alpha=0.3)
    fig.tight_layout()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=150)


if __name__ == "__main__":
    main()
