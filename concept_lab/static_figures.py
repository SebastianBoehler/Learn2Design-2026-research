"""Generate the concept lab's deterministic static teaching supplement."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Callable

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from .teaching_model import feasible_point, teaching_surface


FIGURE_STEMS = ("concept-core-loop", "concept-search-plane", "concept-reset-fork")
INK = "#14213d"
TEAL = "#0f766e"
ORANGE = "#d97706"
RED = "#b42318"
PAPER = "#f8f6f0"


def _configure() -> None:
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.facecolor": PAPER,
            "figure.facecolor": PAPER,
            "svg.fonttype": "none",
            "svg.hashsalt": "learn2design-concept-lab",
        }
    )


def _badge(fig: plt.Figure) -> None:
    fig.text(
        0.02,
        0.02,
        "SCHEMATIC · not measured UIFO geometry",
        color=ORANGE,
        fontsize=8,
        weight="bold",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "#fff4da", "edgecolor": ORANGE},
    )


def _save(fig: plt.Figure, output: Path, stem: str) -> list[Path]:
    generated: list[Path] = []
    metadata = {"Title": stem, "Creator": "Learn2Design concept lab", "CreationDate": None, "ModDate": None}
    for suffix in ("svg", "pdf", "png"):
        path = output / f"{stem}.{suffix}"
        format_metadata = {"Date": None} if suffix == "svg" else metadata
        if suffix == "png":
            format_metadata = {"Title": stem, "Author": "Learn2Design concept lab"}
        fig.savefig(path, dpi=180, bbox_inches="tight", metadata=format_metadata)
        generated.append(path)
    plt.close(fig)
    return generated


def _core_loop() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.2, 3.5))
    ax.set_xlim(-0.3, 5.3)
    ax.set_ylim(-0.8, 1.0)
    ax.axis("off")
    labels = [
        (0, "Fixed topology", "graph"),
        (1, "Bounded design", "θ = map(z)"),
        (2, "Simulator", "curve + powers"),
        (3, "Scored state", "loss + feasible?"),
        (4, "Optimizer", "point + memory"),
        (5, "Archive", "best feasible"),
    ]
    for x, title, detail in labels:
        ax.text(
            x,
            0.2,
            f"{title}\n{detail}",
            ha="center",
            va="center",
            color=INK,
            weight="bold",
            bbox={"boxstyle": "round,pad=0.65", "facecolor": "white", "edgecolor": TEAL, "linewidth": 1.5},
        )
        if x < 5:
            ax.annotate("", (x + 0.66, 0.2), (x + 0.38, 0.2), arrowprops={"arrowstyle": "->", "color": INK})
    ax.annotate(
        "reset / continue",
        (4.0, -0.28),
        (5.0, -0.28),
        ha="center",
        arrowprops={"arrowstyle": "->", "color": ORANGE, "connectionstyle": "arc3,rad=-0.32"},
        color=ORANGE,
    )
    ax.set_title(
        "One algorithm must repeat this loop on unseen detector topologies",
        loc="left",
        color=INK,
        size=14,
        weight="bold",
    )
    _badge(fig)
    return fig


def _search_plane() -> plt.Figure:
    grid = np.linspace(-2.4, 2.4, 180)
    x, y = np.meshgrid(grid, grid)
    loss = np.vectorize(teaching_surface)(x, y)
    feasible = np.vectorize(feasible_point)(x, y)
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    contour = ax.contourf(x, y, loss, levels=18, cmap="viridis_r", alpha=0.9)
    ax.contour(x, y, feasible.astype(float), levels=[0.5], colors=["white"], linewidths=2.2)
    ax.contourf(x, y, feasible.astype(float), levels=[-0.5, 0.5], colors=[RED], alpha=0.13)
    ax.scatter([-0.8], [0.6], marker="*", s=180, color="#facc15", edgecolor=INK, label="best feasible archive")
    ax.scatter([1.1], [-0.4], s=70, color="white", edgecolor=INK, label="current point")
    ax.annotate("gradient", (0.55, -0.05), (1.1, -0.4), arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 2})
    ax.set(xlabel="normalized coordinate 1", ylabel="normalized coordinate 2", xlim=(-2.4, 2.4), ylim=(-2.4, 2.4))
    ax.set_title("A 2D window into a roughly 200-dimensional search", loc="left", color=INK, weight="bold")
    ax.legend(loc="lower left", framealpha=0.95)
    fig.colorbar(contour, ax=ax, label="analytic teaching loss")
    _badge(fig)
    return fig


def _reset_fork() -> plt.Figure:
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.5), sharex=True, sharey=True)
    actions = [
        ("Continue", (1.1, -0.4), [(1.1, -0.4), (0.7, -0.1), (0.25, 0.05)], INK),
        ("Reset state", (1.1, -0.4), [(1.1, -0.4), (0.55, 0.2), (-0.05, 0.38)], TEAL),
        ("Reanchor + reset", (-0.8, 0.6), [(-0.8, 0.6), (-0.5, 0.45), (-0.28, 0.22)], ORANGE),
    ]
    for ax, (title, start, path, color) in zip(axes, actions, strict=True):
        points = np.array(path)
        ax.plot(points[:, 0], points[:, 1], "o-", color=color, lw=2)
        ax.scatter([-0.8], [0.6], marker="*", s=140, color="#facc15", edgecolor=INK)
        ax.scatter(*start, s=55, color="white", edgecolor=color, zorder=4)
        ax.set_title(title, color=color, weight="bold")
        ax.set(xlim=(-1.3, 1.5), ylim=(-0.8, 1.0), xlabel="coordinate 1")
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("coordinate 2")
    fig.suptitle("The same fork state, three different state transitions", x=0.04, ha="left", color=INK, weight="bold")
    _badge(fig)
    return fig


def generate_figures(output: Path) -> list[Path]:
    _configure()
    output.mkdir(parents=True, exist_ok=True)
    builders: dict[str, Callable[[], plt.Figure]] = {
        "concept-core-loop": _core_loop,
        "concept-search-plane": _search_plane,
        "concept-reset-fork": _reset_fork,
    }
    return [path for stem in FIGURE_STEMS for path in _save(builders[stem](), output, stem)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    generate_figures(args.output)


if __name__ == "__main__":
    main()
