#!/usr/bin/env python3
"""Build publication figures from authoritative Learn2Design JSON/CSV evidence."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXP048 = ROOT / ".weco/overnight_a100/exp048_dynamic_archive_timing/results"
OUT = ROOT / "technical_report/figures"
FIXED = "arm-fixed-reset20-archive60-adam-0.2.json"
DYNAMIC = "arm-dynamic-reset20-archive-evidence-adam-0.2.json"
BLUE = "#176B87"
ORANGE = "#D97706"
GREEN = "#238636"
RED = "#B42318"
GREY = "#667085"


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def trace_xy(row: dict) -> tuple[np.ndarray, np.ndarray]:
    points = [
        (item["elapsed"] / row["budget_seconds"], item["best_feasible_loss"])
        for item in row["diagnostic_trace"]
        if item["best_feasible_loss"] is not None
    ]
    return np.asarray([x for x, _ in points]), np.asarray([y for _, y in points])


def save(fig: plt.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_exp048() -> None:
    gate = read_json(EXP048 / "gate_report.json")
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), constrained_layout=True)

    for ax, pair in zip(axes.flat[:3], gate["pairs"], strict=True):
        seed = pair["topology_seed"]
        folder = EXP048 / f"topology{seed}/optimizer48101"
        fixed = read_json(folder / FIXED)
        dynamic = read_json(folder / DYNAMIC)
        for row, color, label in (
            (fixed, GREY, "fixed 60%"),
            (dynamic, BLUE, "evidence timed"),
        ):
            x, y = trace_xy(row)
            ax.step(x, y, where="post", color=color, linewidth=1.5, label=label)
        ax.axvline(0.2, color=GREEN, linewidth=0.9, linestyle=":")
        ax.axvline(0.6, color=GREY, linewidth=1.0, linestyle="--")
        event = pair["dynamic_second_reset"]
        x_reset = event["observed_fraction"]
        ax.axvline(x_reset, color=ORANGE, linewidth=1.1, linestyle="--")
        ax.text(
            x_reset,
            0.98,
            f"{100*x_reset:.0f}% {event['timing_action']}",
            color=ORANGE,
            fontsize=7,
            ha="right" if x_reset > 0.7 else "left",
            va="top",
            rotation=90,
            transform=ax.get_xaxis_transform(),
        )
        ax.set_title(f"Topology {seed}: Δ={pair['delta']:+.3f}", fontsize=9)
        ax.set_xlim(0, 1)
        ax.set_xlabel("scored-clock fraction")
        ax.set_ylabel("best feasible loss")
        ax.grid(alpha=0.18)

    ax = axes.flat[3]
    seeds = [pair["topology_seed"] for pair in gate["pairs"]]
    deltas = np.asarray([pair["delta"] for pair in gate["pairs"]])
    colors = [GREEN if value < 0 else RED for value in deltas]
    ax.axhline(0, color="black", linewidth=0.8)
    ax.bar([str(seed) for seed in seeds], deltas, color=colors, width=0.62)
    ax.axhline(
        gate["gate"]["paired_mean_delta"], color=BLUE, linewidth=1.2, linestyle="--"
    )
    ax.text(
        0.98,
        gate["gate"]["paired_mean_delta"],
        f" mean {gate['gate']['paired_mean_delta']:+.3f}",
        color=BLUE,
        fontsize=8,
        ha="right",
        va="bottom",
        transform=ax.get_yaxis_transform(),
    )
    ax.set_title("Paired effect (dynamic − fixed)", fontsize=9)
    ax.set_xlabel("topology seed")
    ax.set_ylabel("final loss difference")
    ax.grid(axis="y", alpha=0.18)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False)
    save(fig, "exp048_reset_timing")


def plot_gate_history() -> None:
    wanted = ["EXP-041", "EXP-043", "EXP-045", "EXP-046", "EXP-047", "EXP-048"]
    rows = []
    table = ROOT / "research_artifact/evidence/tables/paired_gates.csv"
    with table.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["experiment_id"] in wanted:
                if row["experiment_id"] == "EXP-041" and "/final/" not in row["path"]:
                    continue
                rows.append(row)
    rows.sort(key=lambda row: wanted.index(row["experiment_id"]))

    labels = [row["experiment_id"].replace("EXP-", "") for row in rows]
    effects = np.asarray([float(row["mean_delta_candidate_minus_control"]) for row in rows])
    sem = np.asarray([float(row["sem_delta"]) for row in rows])
    passed = [row["passed"] == "True" for row in rows]
    colors = [GREEN if flag else RED for flag in passed]

    fig, ax = plt.subplots(figsize=(7.2, 2.8), constrained_layout=True)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.errorbar(labels, effects, yerr=sem, fmt="none", ecolor=GREY, capsize=3)
    ax.scatter(labels, effects, c=colors, s=48, zorder=3)
    for x, effect, row in zip(labels, effects, rows, strict=True):
        ax.annotate(
            f"{int(row['candidate_wins'])}/{int(row['n_pairs'])}",
            (x, effect),
            xytext=(0, 7 if effect >= 0 else -12),
            textcoords="offset points",
            ha="center",
            fontsize=7,
        )
    ax.set_xlabel("experiment (label = candidate wins / pairs)")
    ax.set_ylabel("paired mean Δ\n(candidate − control)")
    ax.set_title("Reset hypotheses changed sign across topology samples")
    ax.grid(axis="y", alpha=0.18)
    save(fig, "reset_gate_history")


def plot_paper_summary() -> None:
    gate = read_json(EXP048 / "gate_report.json")
    fig, (timeline, paired) = plt.subplots(
        1, 2, figsize=(7.2, 2.35), constrained_layout=True
    )
    seeds = [pair["topology_seed"] for pair in gate["pairs"]]
    y = np.arange(len(seeds))
    timeline.scatter([0.2] * len(y), y, marker="o", color=GREEN, label="shared reset")
    timeline.scatter([0.6] * len(y), y, marker="x", color=GREY, label="fixed second")
    dynamic_x = [pair["dynamic_second_reset"]["observed_fraction"] for pair in gate["pairs"]]
    timeline.scatter(dynamic_x, y, marker="D", color=ORANGE, label="dynamic second")
    for yi, pair in zip(y, gate["pairs"], strict=True):
        event = pair["dynamic_second_reset"]
        timeline.text(
            event["observed_fraction"] + (0.015 if event["observed_fraction"] > 0.7 else -0.02),
            yi,
            event["timing_action"],
            va="center",
            ha="left" if event["observed_fraction"] > 0.7 else "right",
            fontsize=7,
            color=ORANGE,
        )
    timeline.set_yticks(y, [str(seed) for seed in seeds])
    timeline.invert_yaxis()
    timeline.set_xlim(0, 1)
    timeline.set_xlabel("scored-clock fraction")
    timeline.set_ylabel("topology seed")
    timeline.set_title("Identical actions, different second-reset time")
    timeline.grid(axis="x", alpha=0.18)
    handles, labels = timeline.get_legend_handles_labels()
    timeline.legend(
        handles,
        labels,
        frameon=False,
        fontsize=7,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.30),
        ncol=3,
    )

    for yi, pair in zip(y, gate["pairs"], strict=True):
        paired.plot(
            [0, 1],
            [pair["fixed_loss"], pair["dynamic_loss"]],
            color=GREEN if pair["delta"] < 0 else RED,
            linewidth=1.3,
            marker="o",
        )
        paired.text(1.04, pair["dynamic_loss"], f"{pair['delta']:+.2f}", va="center", fontsize=7)
    paired.set_xticks([0, 1], ["fixed", "dynamic"])
    paired.set_xlim(-0.12, 1.25)
    paired.set_ylabel("best feasible loss")
    paired.set_title("Two rescues, one regression; mean Δ = −0.824")
    paired.grid(axis="y", alpha=0.18)
    save(fig, "exp048_paper_summary")


def plot_refreeze_sensitivity() -> None:
    gate = read_json(EXP048 / "gate_report.json")
    old_path = ROOT / (
        ".weco/overnight_a100/exp048_dynamic_archive_timing/invalid_results/"
        "fingerprint-82f775f8/topology123/optimizer48101/"
        "arm-fixed-reset20-archive60-adam-0.2.json"
    )
    old_fixed = read_json(old_path)["best_feasible_loss"]
    final_deltas = np.asarray([pair["delta"] for pair in gate["pairs"]])
    sensitivity = final_deltas.copy()
    sensitivity[0] = gate["pairs"][0]["dynamic_loss"] - old_fixed
    means = [final_deltas.mean(), sensitivity.mean()]

    fig, ax = plt.subplots(figsize=(5.6, 2.6), constrained_layout=True)
    positions = np.arange(3)
    ax.scatter(positions - 0.08, final_deltas, color=BLUE, label="final rerun")
    ax.scatter(positions + 0.08, sensitivity, color=ORANGE, label="old seed-123 row")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axhline(means[0], color=BLUE, linestyle="--", linewidth=1)
    ax.axhline(means[1], color=ORANGE, linestyle="--", linewidth=1)
    ax.text(2.45, means[0], f"final mean {means[0]:+.3f}", color=BLUE, va="bottom", fontsize=8)
    ax.text(2.45, means[1], f"sensitivity {means[1]:+.3f}", color=ORANGE, va="top", fontsize=8)
    ax.set_xticks(positions, ["123", "124", "125"])
    ax.set_xlim(-0.4, 3.5)
    ax.set_xlabel("topology seed")
    ax.set_ylabel("dynamic − fixed loss")
    ax.set_title("EXP-048 direction survives the post-paid-refreeze sensitivity")
    ax.legend(frameon=False, fontsize=7)
    ax.grid(axis="y", alpha=0.18)
    save(fig, "exp048_refreeze_sensitivity")


def main() -> None:
    plt.rcParams.update(
        {
            "font.size": 8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
        }
    )
    plot_exp048()
    plot_gate_history()
    plot_paper_summary()
    plot_refreeze_sensitivity()


if __name__ == "__main__":
    main()
