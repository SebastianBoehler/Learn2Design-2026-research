#!/usr/bin/env python3
"""Visualize measured optimizer dynamics and the planned local landscape slice."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXP049 = ROOT / ".weco/overnight_a100/exp049_fixed_archive_timing/results"
OUT = ROOT / "technical_report/figures"
FIXED60 = "fixed-reset20-archive60-adam-0.2"
FIXED80 = "fixed-reset20-archive80-adam-0.2"
SEEDS = (126, 127, 128, 129, 130)
BLUE = "#176B87"
ORANGE = "#D97706"
GREEN = "#238636"
RED = "#B42318"
GREY = "#667085"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def rows(arm: str) -> list[dict]:
    return [
        read_json(EXP049 / f"topology{seed}/optimizer49101/arm-{arm}.json")
        for seed in SEEDS
    ]


def save(fig: plt.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def step_curve(row: dict, grid: np.ndarray) -> np.ndarray:
    points = [
        (item["elapsed"] / row["budget_seconds"], item["best_feasible_loss"])
        for item in row["diagnostic_trace"]
        if item["best_feasible_loss"] is not None
    ]
    x = np.asarray([point[0] for point in points])
    y = np.asarray([point[1] for point in points])
    indices = np.searchsorted(x, grid, side="right") - 1
    curve = np.full(grid.shape, np.nan)
    valid = indices >= 0
    curve[valid] = y[indices[valid]]
    return curve


def metric_curve(row: dict, metric: str, grid: np.ndarray) -> np.ndarray:
    points = [
        (item["elapsed"] / row["budget_seconds"], item[metric])
        for item in row["diagnostic_trace"]
        if item.get(metric) is not None and np.isfinite(item[metric])
    ]
    return np.interp(grid, [p[0] for p in points], [p[1] for p in points])


def band(ax, grid, matrix, color, label, *, log=False) -> None:
    populated = np.isfinite(matrix).any(axis=0)
    grid = grid[populated]
    matrix = matrix[:, populated]
    center = np.nanmedian(matrix, axis=0)
    low, high = np.nanquantile(matrix, (0.25, 0.75), axis=0)
    ax.plot(grid, center, color=color, linewidth=1.7, label=label)
    ax.fill_between(grid, low, high, color=color, alpha=0.16, linewidth=0)
    if log:
        ax.set_yscale("log")


def reset_lines(ax, second: float = 0.8) -> None:
    ax.axvline(0.2, color=GREEN, linestyle=":", linewidth=1.0)
    ax.axvline(second, color=ORANGE, linestyle="--", linewidth=1.0)


def plot_measured_dynamics() -> None:
    grid = np.linspace(0, 1, 241)
    fixed60, fixed80 = rows(FIXED60), rows(FIXED80)
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 6.2), constrained_layout=True)

    ax = axes[0, 0]
    for samples, color, label in (
        (fixed60, GREY, "second reset at 60%"),
        (fixed80, BLUE, "second reset at 80%"),
    ):
        matrix = np.stack([step_curve(row, grid) for row in samples])
        band(ax, grid, matrix, color, label)
    reset_lines(ax, 0.8)
    ax.axvline(0.6, color=GREY, linestyle="--", linewidth=0.9)
    ax.set(xlabel="scored-clock fraction", ylabel="best feasible loss", title="a  Paired loss trajectories (five topologies)")
    ax.legend(frameon=False, fontsize=7)

    ax = axes[0, 1]
    scatter = None
    for seed, edge, marker, label in (
        (126, GREEN, "o", "seed 126: late reset wins"),
        (128, RED, "^", "seed 128: late reset loses"),
    ):
        row = fixed80[SEEDS.index(seed)]
        trace = row["diagnostic_trace"][::5]
        grad = np.asarray([item["gradient_norm"] for item in trace])
        update = np.asarray([item["update_norm"] for item in trace])
        progress = np.asarray([item["elapsed"] / row["budget_seconds"] for item in trace])
        valid = (grad > 0) & (update > 0)
        scatter = ax.scatter(
            grad[valid], update[valid], c=progress[valid], cmap="viridis",
            s=13, alpha=0.55, marker=marker, edgecolors=edge, linewidths=0.35,
            rasterized=True, label=label,
        )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set(xlabel="gradient norm", ylabel="effective Adam step norm", title="b  Optimizer phase portrait (measured)")
    ax.legend(frameon=False, fontsize=7)
    fig.colorbar(scatter, ax=ax, label="scored-clock fraction", shrink=0.82)

    ax = axes[1, 0]
    updates = np.stack([metric_curve(row, "update_norm", grid) for row in fixed80])
    band(ax, grid, updates, BLUE, "median and IQR", log=True)
    reset_lines(ax)
    ax.set(xlabel="scored-clock fraction", ylabel="effective step norm (log)", title="c  Step length changes despite fixed base LR = 0.2")

    ax = axes[1, 1]
    alignment = np.stack([metric_curve(row, "descent_alignment", grid) for row in fixed80])
    band(ax, grid, alignment, ORANGE, "median and IQR")
    ax.axhline(0, color="black", linewidth=0.8)
    reset_lines(ax)
    ax.set(xlabel="scored-clock fraction", ylabel="−cos(gradient, update)", title="d  Directional efficiency and momentum conflict")
    ax.text(0.02, 0.04, "below zero = update conflicts with local descent", transform=ax.transAxes, fontsize=7, color=GREY)

    for ax in axes.flat:
        ax.grid(alpha=0.18)
    fig.suptitle("EXP-049 optimizer geometry: real traces, not a reconstructed landscape", fontsize=11)
    save(fig, "exp049_optimizer_geometry")


def _surface(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    bowl = 0.16 * (x**2 + 0.8 * y**2)
    shallow = -1.8 * np.exp(-((x + 1.05) ** 2 / 0.75 + (y - 0.55) ** 2 / 0.55))
    deep = -3.3 * np.exp(-((x - 1.15) ** 2 / 0.42 + (y + 0.7) ** 2 / 0.5))
    ridge = 0.9 * np.exp(-(x**2 / 0.16 + (y + 0.05) ** 2 / 1.7))
    return bowl + shallow + deep + ridge + 3.2


def arrow_path(ax, x, y, color, label, *, linestyle="-") -> None:
    ax.plot(x, y, color=color, linewidth=1.8, linestyle=linestyle, label=label, zorder=5)
    indices = np.linspace(2, len(x) - 2, 7, dtype=int)
    ax.quiver(
        x[indices - 1], y[indices - 1], x[indices] - x[indices - 1], y[indices] - y[indices - 1],
        angles="xy", scale_units="xy", scale=1, color=color, width=0.005, zorder=6,
    )


def plot_landscape_concept() -> None:
    x = np.linspace(-3.0, 3.0, 260)
    y = np.linspace(-2.5, 2.5, 230)
    xx, yy = np.meshgrid(x, y)
    zz = _surface(xx, yy)
    infeasible = ((xx + 2.15) / 0.75) ** 2 + ((yy - 1.55) / 0.55) ** 2 < 1

    fig, ax = plt.subplots(figsize=(7.2, 5.2), constrained_layout=True)
    levels = np.linspace(np.nanmin(zz), np.nanpercentile(zz, 95), 22)
    filled = ax.contourf(xx, yy, zz, levels=levels, cmap="cividis_r", alpha=0.86)
    ax.contour(xx, yy, zz, levels=levels[::2], colors="white", linewidths=0.35, alpha=0.5)
    ax.contourf(xx, yy, infeasible, levels=(0.5, 1.5), colors=("#D0D5DD",), alpha=0.9)

    t = np.linspace(0, 1, 38)
    prefix_x = -2.65 + 1.75 * t
    prefix_y = 1.2 - 0.72 * t + 0.18 * np.sin(2 * np.pi * t)
    cont_x = -0.9 + 0.28 * np.sin(2.5 * np.pi * t) * (1 - 0.55 * t)
    cont_y = 0.48 + 0.22 * np.cos(2.5 * np.pi * t) * (1 - 0.55 * t)
    retry_x = -1.12 + 2.28 * t
    retry_y = 0.55 - 1.25 * t - 0.18 * np.sin(np.pi * t)
    arrow_path(ax, prefix_x, prefix_y, BLUE, "shared prefix")
    arrow_path(ax, cont_x, cont_y, GREY, "continue full Adam state")
    ax.plot([cont_x[-1], prefix_x[-1]], [cont_y[-1], prefix_y[-1]], color=GREEN, linestyle="--", linewidth=1.4, label="archive reanchor jump")
    arrow_path(ax, retry_x, retry_y, GREEN, "fresh Adam state from archive")
    ax.scatter(prefix_x[-1], prefix_y[-1], marker="*", s=150, color=ORANGE, edgecolor="white", linewidth=0.7, zorder=8)
    ax.text(prefix_x[-1] - 0.08, prefix_y[-1] + 0.2, "best feasible archive", ha="center", fontsize=8)
    ax.scatter(retry_x[-1], retry_y[-1], marker="*", s=150, color=GREEN, edgecolor="white", linewidth=0.7, zorder=8)
    ax.text(-2.55, -2.18, "Gray = infeasible\nArrow length = effective step, not base LR", fontsize=8, color="#344054")
    ax.text(0.99, 0.02, "SCHEMATIC — future panel uses measured parameter snapshots", transform=ax.transAxes, ha="right", fontsize=8, color=RED, weight="bold")
    ax.set(xlabel="trajectory direction 1", ylabel="trajectory direction 2", title="How a measured local 2D loss slice will explain reset behavior")
    ax.legend(frameon=True, facecolor="white", framealpha=0.9, fontsize=8, loc="upper right")
    fig.colorbar(filled, ax=ax, label="loss on local 2D slice")
    save(fig, "loss_landscape_slice_concept")


def main() -> None:
    plt.rcParams.update(
        {
            "font.size": 8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
        }
    )
    plot_measured_dynamics()


if __name__ == "__main__":
    main()
