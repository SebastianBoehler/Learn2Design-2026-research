#!/usr/bin/env python3
"""Plot normalized anytime behavior across every curve-bearing campaign run."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / ".weco/overnight_a100/analysis/campaign_atlas/artifacts/run_catalog.csv"
OUTPUT = ROOT / "technical_report/figures/all_runs_normalized_anytime"
CHECKPOINTS = np.asarray([0.25, 0.50, 0.75, 1.00])
FAMILY_COLORS = {
    "Adam-like": "#2563eb",
    "schedule/reset": "#ea580c",
    "population/search": "#7c3aed",
    "semantic init": "#059669",
    "curvature/local": "#dc2626",
    "geometry/constraint": "#0891b2",
    "Weco candidate": "#6b7280",
}


def load_curves() -> list[dict[str, object]]:
    with CATALOG.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    curves: list[dict[str, object]] = []
    for row in rows:
        values = [row[f"curve_{point}"] for point in (25, 50, 75, 100)]
        if row["performance_evidence"] == "False" or not all(values):
            continue
        curves.append({**row, "curve": np.asarray(values, dtype=float)})
    return curves


def mean_sem(matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    center = matrix.mean(axis=0)
    if len(matrix) == 1:
        return center, np.zeros_like(center)
    return center, matrix.std(axis=0, ddof=1) / math.sqrt(len(matrix))


def top_groups(rows: list[dict[str, object]], limit: int = 8) -> list[dict[str, object]]:
    grouped: defaultdict[tuple[str, float], list[float]] = defaultdict(list)
    for row in rows:
        key = (str(row["algorithm"]), float(row["effective_budget_seconds"]))
        grouped[key].append(float(row["best_feasible_loss"]))
    ranked = []
    for (algorithm, budget), values in grouped.items():
        if len(values) < 3:
            continue
        array = np.asarray(values)
        ranked.append(
            {
                "algorithm": algorithm,
                "budget": budget,
                "n": len(array),
                "mean": float(array.mean()),
                "sem": float(array.std(ddof=1) / math.sqrt(len(array))),
            }
        )
    ranked = sorted(ranked, key=lambda item: float(item["mean"]))
    required = {
        ("submission-archive20-archive60-adam-0.2", 1200.0),
        ("plain-strict-clock-adam-0.2", 1200.0),
    }
    selected = ranked[: limit - len(required)]
    present = {(str(item["algorithm"]), float(item["budget"])) for item in selected}
    selected.extend(
        item
        for item in ranked
        if (str(item["algorithm"]), float(item["budget"])) in required - present
    )
    return sorted(selected, key=lambda item: float(item["mean"]))


def compact_name(name: str) -> str:
    replacements = {
        "submission-archive20-archive60-adam-0.2": "archive 20% + 60%",
        "fixed-reset20-reset60-archive-adam-0.2": "archive 20% + current 60%",
        "plain-strict-clock-adam-0.2": "plain Adam",
        "semantic-overlay-adam-0.2": "semantic-overlay Adam",
        "dynamic-reset20-archive-evidence-adam-0.2": "dynamic archive reset",
        "midpoint-moment-reset-adam-0.2": "midpoint moment reset",
    }
    return replacements.get(name, name.replace("-adam-0.2", "").replace("-", " "))


def plot(rows: list[dict[str, object]]) -> None:
    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.labelsize": 9,
            "legend.fontsize": 7.5,
            "figure.facecolor": "white",
            "axes.facecolor": "#fbfdff",
            "axes.edgecolor": "#94a3b8",
            "axes.grid": True,
            "grid.alpha": 0.22,
            "grid.linewidth": 0.7,
        }
    )
    fig, (ax_curve, ax_top) = plt.subplots(
        1, 2, figsize=(12.4, 5.4), gridspec_kw={"width_ratios": [1.55, 1]}, constrained_layout=True
    )

    by_family: defaultdict[str, list[np.ndarray]] = defaultdict(list)
    for row in rows:
        family = str(row["method_family"])
        curve = np.asarray(row["curve"])
        by_family[family].append(curve)
        ax_curve.plot(CHECKPOINTS, curve, color=FAMILY_COLORS[family], alpha=0.045, lw=0.65)
    for family, curves in sorted(by_family.items(), key=lambda item: -len(item[1])):
        matrix = np.asarray(curves)
        center, error = mean_sem(matrix)
        color = FAMILY_COLORS[family]
        ax_curve.fill_between(CHECKPOINTS, center - error, center + error, color=color, alpha=0.15)
        ax_curve.plot(CHECKPOINTS, center, color=color, lw=2.3, marker="o", ms=3.5, label=f"{family} (n={len(matrix)})")
    ax_curve.set_xlim(0.22, 1.03)
    ax_curve.set_xticks(CHECKPOINTS, ["25%", "50%", "75%", "100%"])
    ax_curve.set_ylim(0.25, 5.55)
    ax_curve.set_xlabel("Normalized scored-arm time")
    ax_curve.set_ylabel("Best feasible loss (lower is better)")
    ax_curve.set_title(f"A  All curve-bearing runs through EXP-053 (n={len(rows)})", loc="left")
    ax_curve.legend(ncol=2, frameon=True, loc="upper right")
    ax_curve.text(
        0.01,
        0.02,
        "Thin: individual run  ·  Thick: family mean  ·  Band: ±1 SEM\n"
        "Normalized fractions align progress, not absolute wall-clock budgets.",
        transform=ax_curve.transAxes,
        fontsize=7.5,
        color="#475569",
        va="bottom",
    )

    groups = list(reversed(top_groups(rows)))
    y = np.arange(len(groups))
    means = np.asarray([group["mean"] for group in groups], dtype=float)
    errors = np.asarray([group["sem"] for group in groups], dtype=float)
    colors = ["#ea580c" if "reset" in str(group["algorithm"]) or "archive" in str(group["algorithm"]) else "#2563eb" for group in groups]
    for index, (center, error, color) in enumerate(zip(means, errors, colors, strict=True)):
        ax_top.errorbar(center, index, xerr=error, fmt="o", color=color, ms=5.5, elinewidth=1.5, capsize=3)
    labels = [f"{compact_name(str(group['algorithm']))}\n{float(group['budget']) / 60:g} min · n={group['n']}" for group in groups]
    ax_top.set_yticks(y, labels)
    ax_top.set_xlabel("Final mean loss ±1 SEM")
    ax_top.set_title("B  Strong repeated screens plus the EXP-051 pair", loc="left")
    ax_top.set_xlim(left=0.25)
    ax_top.text(
        0.99,
        0.02,
        "Descriptive screen only: groups differ in topology sets and clocks.",
        transform=ax_top.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.5,
        color="#475569",
    )

    fig.suptitle("Learn2Design campaign anytime atlas", fontsize=15, fontweight="bold")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    for suffix in (".png", ".pdf"):
        fig.savefig(OUTPUT.with_suffix(suffix), dpi=260, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot(load_curves())
