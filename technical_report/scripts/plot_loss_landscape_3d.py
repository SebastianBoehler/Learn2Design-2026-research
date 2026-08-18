#!/usr/bin/env python3
"""Render the reset/basin concept as static and interactive 3D surfaces."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from plot_optimizer_geometry import BLUE, GREEN, GREY, ORANGE, OUT, RED, _surface  # noqa: E402

PURPLE = "#7A5AF8"


def paths() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    t = np.linspace(0, 1, 48)
    prefix = (
        -2.65 + 1.75 * t,
        1.2 - 0.72 * t + 0.18 * np.sin(2 * np.pi * t),
    )
    continuation = (
        -0.9 + 0.42 * t + 0.13 * np.sin(3 * np.pi * t) * (1 - t),
        0.48 + 0.48 * t + 0.16 * np.sin(2 * np.pi * t) * (1 - t),
    )
    current_reset = (
        continuation[0][-1] + (-1.05 - continuation[0][-1]) * t + 0.12 * np.sin(2 * np.pi * t) * (1 - t),
        continuation[1][-1] + (0.56 - continuation[1][-1]) * t - 0.10 * np.sin(np.pi * t),
    )
    archive_retry = (
        prefix[0][-1] - 0.34 * t + 0.11 * np.sin(2 * np.pi * t),
        prefix[1][-1] - 0.03 * t + 0.28 * np.sin(np.pi * t),
    )
    jump_t = np.linspace(0, 1, 18)
    archive_jump = (
        continuation[0][-1] + (prefix[0][-1] - continuation[0][-1]) * jump_t,
        continuation[1][-1] + (prefix[1][-1] - continuation[1][-1]) * jump_t,
    )
    perturb_t = np.linspace(0, 1, 24)
    perturb = (
        prefix[0][-1] + (0.28 - prefix[0][-1]) * perturb_t,
        prefix[1][-1] + (-0.14 - prefix[1][-1]) * perturb_t + 0.10 * np.sin(np.pi * perturb_t),
    )
    basin_hop = (
        perturb[0][-1] + (1.15 - perturb[0][-1]) * t,
        perturb[1][-1] + (-0.70 - perturb[1][-1]) * t - 0.12 * np.sin(np.pi * t),
    )
    return {
        "prefix": prefix,
        "continuation": continuation,
        "current_reset": current_reset,
        "archive_jump": archive_jump,
        "archive_retry": archive_retry,
        "perturb": perturb,
        "basin_hop": basin_hop,
    }


def surface_grid(size: int = 180):
    x = np.linspace(-3.0, 3.0, size)
    y = np.linspace(-2.5, 2.5, size)
    xx, yy = np.meshgrid(x, y)
    zz = _surface(xx, yy)
    infeasible = ((xx + 2.15) / 0.75) ** 2 + ((yy - 1.55) / 0.55) ** 2 < 1
    return xx, yy, zz, infeasible


def path_z(x: np.ndarray, y: np.ndarray, lift: float = 0.07) -> np.ndarray:
    return _surface(x, y) + lift


def static_figure() -> None:
    xx, yy, zz, infeasible = surface_grid()
    route = paths()
    fig = plt.figure(figsize=(8.2, 6.3), constrained_layout=True)
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(xx, yy, zz, cmap="cividis_r", alpha=0.70, linewidth=0, antialiased=True)
    gray = np.where(infeasible, zz + 0.035, np.nan)
    ax.plot_surface(xx, yy, gray, color="#B8C0CC", alpha=0.82, linewidth=0)

    styles = {
        "prefix": (BLUE, "-", "shared prefix"),
        "continuation": (GREY, "-", "continue full Adam state"),
        "current_reset": (ORANGE, "-", "post-reset retry from same θ"),
        "archive_jump": (GREEN, "--", "archive reanchor: parameter teleport"),
        "archive_retry": (GREEN, "-", "fresh Adam retry from archive"),
        "perturb": (PURPLE, "--", "parameter perturbation (untested)"),
        "basin_hop": (PURPLE, "-", "perturbed basin hop (not EXP-052)"),
    }
    for name, (x, y) in route.items():
        color, style, label = styles[name]
        z = path_z(x, y, 0.42 if name in {"archive_jump", "perturb"} else 0.24)
        ax.plot(
            x, y, z, color=color, linestyle=style, linewidth=4.0,
            marker="o" if style == "-" else None, markevery=6, markersize=3.2,
            label=label, zorder=20,
        )
        if style == "-":
            indices = np.linspace(4, len(x) - 2, 6, dtype=int)
            ax.quiver(
                x[indices - 1], y[indices - 1], z[indices - 1],
                x[indices] - x[indices - 1], y[indices] - y[indices - 1], z[indices] - z[indices - 1],
                color=color, arrow_length_ratio=0.35, linewidth=1.2, normalize=False,
            )

    reset_x, reset_y = route["continuation"][0][-1], route["continuation"][1][-1]
    reset_z = float(path_z(reset_x, reset_y, 0.24))
    ax.plot(
        [reset_x, reset_x], [reset_y, reset_y], [reset_z, reset_z + 0.55],
        color=ORANGE, linestyle=":", linewidth=2.2,
        label="state reset only: θ fixed; Adam m/v/t → 0",
    )
    ax.scatter(reset_x, reset_y, reset_z, marker="D", s=58, color=ORANGE, edgecolor="white", linewidth=0.7, depthshade=False)
    ax.text(reset_x + 0.08, reset_y, reset_z + 0.58, "same θ\nnew optimizer state", color=ORANGE, fontsize=8)

    archive_x, archive_y = route["prefix"][0][-1], route["prefix"][1][-1]
    final_x, final_y = route["basin_hop"][0][-1], route["basin_hop"][1][-1]
    ax.scatter(archive_x, archive_y, path_z(archive_x, archive_y, 0.35), marker="*", s=180, color=ORANGE, edgecolor="white", linewidth=0.8, depthshade=False)
    ax.scatter(final_x, final_y, path_z(final_x, final_y, 0.35), marker="*", s=180, color=PURPLE, edgecolor="white", linewidth=0.8, depthshade=False)
    ax.text(archive_x - 0.35, archive_y, path_z(archive_x, archive_y, 0.65), "best feasible archive", fontsize=8)
    ax.set(xlabel="trajectory direction 1", ylabel="trajectory direction 2", zlabel="loss")
    ax.set_title("Different meanings of reset in optimizer and parameter space", pad=16)
    ax.view_init(elev=29, azim=-62)
    ax.legend(loc="upper left", fontsize=7, framealpha=0.9)
    ax.text2D(0.99, 0.02, "SCHEMATIC — EXP-052 tests orange and green, not purple", transform=ax.transAxes, ha="right", color=RED, fontsize=8, weight="bold")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "loss_landscape_3d_concept.pdf", bbox_inches="tight")
    fig.savefig(OUT / "loss_landscape_3d_concept.png", dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def interactive_figure() -> None:
    xx, yy, zz, infeasible = surface_grid(130)
    route = paths()
    figure = go.Figure()
    figure.add_trace(go.Surface(x=xx, y=yy, z=zz, colorscale="Cividis", reversescale=True, opacity=0.9, colorbar={"title": "loss"}, name="local loss slice", hovertemplate="d1=%{x:.2f}<br>d2=%{y:.2f}<br>loss=%{z:.3f}<extra></extra>"))
    figure.add_trace(go.Surface(x=xx, y=yy, z=np.where(infeasible, zz + 0.04, np.nan), colorscale=[[0, "#B8C0CC"], [1, "#B8C0CC"]], showscale=False, opacity=0.96, name="infeasible"))
    styles = {
        "prefix": (BLUE, "solid", "shared prefix"),
        "continuation": (GREY, "solid", "continue full Adam state"),
        "current_reset": (ORANGE, "solid", "post-reset retry from same θ"),
        "archive_jump": (GREEN, "dash", "archive reanchor: parameter teleport"),
        "archive_retry": (GREEN, "solid", "fresh Adam retry from archive"),
        "perturb": (PURPLE, "dash", "parameter perturbation (untested)"),
        "basin_hop": (PURPLE, "solid", "perturbed basin hop (not EXP-052)"),
    }
    for name, (x, y) in route.items():
        color, dash, label = styles[name]
        figure.add_trace(
            go.Scatter3d(
                x=x, y=y, z=path_z(x, y, 0.14 if name in {"archive_jump", "perturb"} else 0.08),
                mode="lines" if dash == "dash" else "lines+markers", name=label,
                line={"color": color, "width": 8, "dash": dash},
                marker={"size": 2.5, "color": color},
                hovertemplate=f"{label}<br>d1=%{{x:.2f}}<br>d2=%{{y:.2f}}<br>loss=%{{z:.3f}}<extra></extra>",
            )
        )
    reset_x, reset_y = route["continuation"][0][-1], route["continuation"][1][-1]
    reset_z = float(path_z(reset_x, reset_y, 0.08))
    figure.add_trace(
        go.Scatter3d(
            x=[reset_x, reset_x], y=[reset_y, reset_y], z=[reset_z, reset_z + 0.45],
            mode="lines+markers+text", name="state reset only: θ fixed; Adam m/v/t → 0",
            line={"color": ORANGE, "width": 6, "dash": "dot"},
            marker={"size": [6, 2], "color": ORANGE, "symbol": ["diamond", "circle"]},
            text=["", "same θ<br>new optimizer state"], textposition="top center",
            hovertemplate="θ unchanged; Adam moments and counter reset<extra></extra>",
        )
    )
    figure.update_layout(
        title="Interactive map of optimizer-state reset, reanchor, and basin hop",
        template="plotly_white",
        scene={
            "xaxis_title": "trajectory direction 1",
            "yaxis_title": "trajectory direction 2",
            "zaxis_title": "loss",
            "camera": {"eye": {"x": 1.55, "y": -1.55, "z": 1.15}},
            "aspectratio": {"x": 1.25, "y": 1.0, "z": 0.72},
        },
        annotations=[{"text": "Schematic: EXP-052 tests orange and green; purple is an untested parameter perturbation", "x": 0.5, "y": 0.01, "xref": "paper", "yref": "paper", "showarrow": False, "font": {"color": RED}}],
        margin={"l": 0, "r": 0, "t": 55, "b": 25},
    )
    html_path = OUT / "loss_landscape_3d_interactive.html"
    figure.write_html(html_path, include_plotlyjs=True)
    normalized = "\n".join(line.rstrip() for line in html_path.read_text().splitlines())
    html_path.write_text(normalized + "\n")


def main() -> None:
    static_figure()
    interactive_figure()


if __name__ == "__main__":
    main()
