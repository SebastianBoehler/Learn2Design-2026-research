#!/usr/bin/env python3
"""Build the final decision dashboard for EXP-051 through EXP-053."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXP051 = ROOT / ".weco/overnight_a100/exp051_submission_vs_adam/results"
EXP052 = ROOT / ".weco/overnight_a100/exp052_reset_mechanism_fork/results"
EXP053 = ROOT / ".weco/overnight_a100/exp053_mechanism_extension/results"
OUT = ROOT / "technical_report/figures"
SEEDS051 = tuple(range(137, 147))
SEEDS052 = (147, 148, 149)
SEEDS053 = (150,)
MECHANISM_SEEDS = SEEDS052 + SEEDS053
CONTROL = "plain-strict-clock-adam-0.2"
CANDIDATE = "submission-archive20-archive60-adam-0.2"
CONTINUE = "continue-full-state"
CURRENT = "current-point-state-reset"
ARCHIVE = "archive-reanchor-state-reset"
BLUE = "#176B87"
ORANGE = "#D97706"
GREEN = "#238636"
RED = "#B42318"
GREY = "#98A2B3"


def read(path: Path) -> dict | None:
    if not path.is_file():
        return None
    row = json.loads(path.read_text(encoding="utf-8"))
    return row if row.get("status") == "success" else None


def arm051(seed: int, arm: str) -> dict | None:
    return read(EXP051 / f"topology{seed}/optimizer51101/arm-{arm}.json")


def tail052(seed: int, arm: str) -> dict | None:
    return read(EXP052 / f"topology{seed}/optimizer52101/tail-{arm}.json")


def tail053(seed: int, arm: str) -> dict | None:
    return read(EXP053 / f"topology{seed}/optimizer53101/tail-{arm}.json")


def mechanism_tail(seed: int, arm: str) -> dict | None:
    return tail052(seed, arm) if seed in SEEDS052 else tail053(seed, arm)


def complete_pairs051() -> list[dict]:
    pairs = []
    for seed in SEEDS051:
        control, candidate = arm051(seed, CONTROL), arm051(seed, CANDIDATE)
        if control and candidate:
            pairs.append(
                {
                    "seed": seed,
                    "control": float(control["best_feasible_loss"]),
                    "candidate": float(candidate["best_feasible_loss"]),
                }
            )
    return pairs


def mechanism_rows() -> dict[str, dict[int, float]]:
    result = {CURRENT: {}, ARCHIVE: {}}
    for seed in MECHANISM_SEEDS:
        control = mechanism_tail(seed, CONTINUE)
        if not control:
            continue
        for arm in result:
            candidate = mechanism_tail(seed, arm)
            if candidate:
                result[arm][seed] = float(candidate["best_feasible_loss"]) - float(
                    control["best_feasible_loss"]
                )
    return result


def plot_exp051_deltas(ax, pairs: list[dict]) -> None:
    by_seed = {pair["seed"]: pair for pair in pairs}
    deltas = []
    colors = []
    for seed in SEEDS051:
        pair = by_seed.get(seed)
        if pair:
            delta = pair["candidate"] - pair["control"]
            deltas.append(delta)
            colors.append(GREEN if delta < 0 else RED)
        else:
            deltas.append(0.0)
            colors.append("white")
    bars = ax.bar([str(seed) for seed in SEEDS051], deltas, color=colors, edgecolor=[GREY if color == "white" else color for color in colors], linewidth=1.1)
    for bar, seed in zip(bars, SEEDS051, strict=True):
        if seed not in by_seed:
            bar.set_hatch("//")
    ax.axhline(0, color="black", linewidth=0.8)
    if pairs:
        mean = np.mean([pair["candidate"] - pair["control"] for pair in pairs])
        label = "final mean" if len(pairs) == len(SEEDS051) else "interim mean"
        ax.axhline(mean, color=BLUE, linestyle="--", linewidth=1.2, label=f"{label} {mean:+.3f}")
        ax.legend(frameon=False, fontsize=7)
    ax.set(xlabel="topology seed", ylabel="submission − Adam loss", title="a  EXP-051 paired effects")


def plot_running_evidence(ax, pairs: list[dict]) -> None:
    if not pairs:
        ax.text(0.5, 0.5, "No complete pairs", transform=ax.transAxes, ha="center")
        return
    deltas = np.asarray([pair["candidate"] - pair["control"] for pair in pairs])
    count = np.arange(1, len(deltas) + 1)
    running = np.cumsum(deltas) / count
    ax.plot(count, running, color=BLUE, marker="o", linewidth=1.7)
    ax.axhline(0, color="black", linewidth=0.8)
    for x, value in zip(count, running, strict=True):
        ax.text(x, value, f" {value:+.2f}", fontsize=6, va="bottom")
    ax.set_xticks(range(1, 11))
    ax.set_xlim(0.7, 10.3)
    ax.set(xlabel="completed topology pairs", ylabel="running paired mean Δ", title="b  Stability as topology breadth increases")


def plot_slopegraph(ax, pairs: list[dict]) -> None:
    ax.axhspan(
        0.8,
        1.4,
        color=GREY,
        alpha=0.15,
        label="organizer AdamGD 4 h reference: 1.1 ± 0.3 SEM",
    )
    ax.axhline(1.1, color=GREY, linestyle=":", linewidth=1.0)
    label_gap = 0.13
    ordered = sorted(pairs, key=lambda pair: pair["candidate"])
    label_y: dict[int, float] = {}
    previous = -np.inf
    for pair in ordered:
        previous = max(pair["candidate"], previous + label_gap)
        label_y[pair["seed"]] = previous
    for pair in pairs:
        delta = pair["candidate"] - pair["control"]
        ax.plot([0, 1], [pair["control"], pair["candidate"]], color=GREEN if delta < 0 else RED, marker="o", linewidth=1.1, alpha=0.85)
        ax.plot(
            [1.01, 1.045],
            [pair["candidate"], label_y[pair["seed"]]],
            color=GREY,
            linewidth=0.5,
        )
        ax.text(1.055, label_y[pair["seed"]], str(pair["seed"]), fontsize=6, va="center")
    ax.set_xticks([0, 1], ["Adam", "submission"])
    ax.set_xlim(-0.15, 1.22)
    ax.set(ylabel="best feasible loss", title="c  20 min endpoints with external 4 h context")
    ax.text(
        -0.12,
        1.34,
        "organizer AdamGD 4 h\n1.1 ± 0.3 SEM; unpaired",
        fontsize=6,
        color=GREY,
        va="top",
    )


def plot_mechanisms(ax, rows: dict[str, dict[int, float]]) -> None:
    if not any(rows.values()):
        ax.axis("off")
        ax.text(
            0.5,
            0.54,
            "EXP-052 running\nno complete forked topology yet",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=11,
            color=GREY,
        )
        ax.set_title("d  EXP-052 causal mechanism screen")
        return
    x = np.arange(len(MECHANISM_SEEDS))
    width = 0.34
    for offset, arm, color, label in (
        (-width / 2, CURRENT, ORANGE, "reset state at current point"),
        (width / 2, ARCHIVE, GREEN, "archive reanchor + reset"),
    ):
        values = [rows[arm].get(seed, 0.0) for seed in MECHANISM_SEEDS]
        bars = ax.bar(x + offset, values, width=width, color=[color if seed in rows[arm] else "white" for seed in MECHANISM_SEEDS], edgecolor=color, label=label)
        for bar, seed in zip(bars, MECHANISM_SEEDS, strict=True):
            if seed not in rows[arm]:
                bar.set_hatch("//")
        ax.bar_label(
            bars,
            labels=[f"{value:+.3f}" if seed in rows[arm] else "" for seed, value in zip(MECHANISM_SEEDS, values, strict=True)],
            padding=2,
            fontsize=5.5,
            color=color,
        )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x, [str(seed) for seed in MECHANISM_SEEDS])
    ax.set_ylim(top=0.10)
    ax.set(
        xlabel="topology seed (150 = fresh extension)",
        ylabel="mechanism − continuation loss",
        title="d  Shared-prefix reset actions (4 topologies)",
    )
    ax.legend(frameon=False, fontsize=7)


def main() -> None:
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white"})
    pairs = complete_pairs051()
    mechanisms = mechanism_rows()
    wins = sum(pair["candidate"] < pair["control"] for pair in pairs)
    mean = np.mean([pair["candidate"] - pair["control"] for pair in pairs]) if pairs else np.nan
    status = "FINAL" if len(pairs) == 10 else "INTERIM — do not promote yet"
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 6.0), constrained_layout=True)
    plot_exp051_deltas(axes[0, 0], pairs)
    plot_running_evidence(axes[0, 1], pairs)
    plot_slopegraph(axes[1, 0], pairs)
    plot_mechanisms(axes[1, 1], mechanisms)
    for ax in axes.flat:
        ax.grid(axis="y", alpha=0.18)
    fig.suptitle(f"First-round submission decision dashboard — {status}\nEXP-051: {len(pairs)}/10 pairs, {wins} wins, mean Δ={mean:+.3f}", fontsize=11)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "submission_decision_dashboard.pdf", bbox_inches="tight")
    fig.savefig(OUT / "submission_decision_dashboard.png", dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
