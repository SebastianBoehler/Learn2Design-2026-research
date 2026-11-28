#!/usr/bin/env python3
"""Illustrate the search geometry using an analytic surface and downhill paths."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap
import numpy as np


WELLS = (
    (-2.17, -0.48, 0.75, 0.57, 0.62),
    (-0.91, 0.73, 1.02, 0.56, 0.65),
    (0.70, -0.72, 1.36, 0.66, 0.72),
    (2.12, 0.54, 0.87, 0.62, 0.62),
)
STARTS = (
    (-3.03, -1.05), (-2.61, 0.20), (-1.23, -1.38),
    (-1.52, 1.49), (-0.16, 1.28), (-0.03, -1.42),
    (1.44, -1.31), (1.62, 1.35), (2.93, 1.01),
)
CARMINE = "#A11E3B"
INK = "#333333"
AUDITION = "#666363"
FADED = "#A5A1A0"
TRIAL_STEPS = 5
REFINEMENT_STEPS = 43
AZIMUTH, ELEVATION = np.deg2rad((-75, 37))
CAMERA_RIGHT = np.array([-np.sin(AZIMUTH), np.cos(AZIMUTH), 0])
CAMERA_UP = np.array([-np.cos(AZIMUTH) * np.sin(ELEVATION),
                      -np.sin(AZIMUTH) * np.sin(ELEVATION), np.cos(ELEVATION)])
CAMERA_DEPTH = np.cross(CAMERA_RIGHT, CAMERA_UP)
CAMERA = np.stack((CAMERA_RIGHT, CAMERA_UP, CAMERA_DEPTH), axis=1)


def loss(x, y):
    surface = 0.11 * np.sin(1.2 * x - 0.35 * y) + 0.07 * np.cos(1.8 * y + 0.25 * x)
    surface += 0.014 * (x**2 + 1.5 * y**2)
    for center_x, center_y, depth, scale_x, scale_y in WELLS:
        radius = ((x - center_x) / scale_x) ** 2 + ((y - center_y) / scale_y) ** 2
        surface -= depth * np.exp(-0.5 * radius)
    return surface


def descend(start):
    points = [np.array(start, dtype=float)]
    delta = np.eye(2) * 1e-4
    for _ in range(REFINEMENT_STEPS):
        position = points[-1]
        gradient = (loss(*(position + delta).T) - loss(*(position - delta).T)) / 2e-4
        step = 0.065 if len(points) <= TRIAL_STEPS else 0.033
        points.append(position - step * gradient)
    return np.array(points)


def select_lineages(paths):
    ordered = sorted(paths, key=lambda path: loss(*path[TRIAL_STEPS]))
    best = ordered[0]
    other = next(path for path in ordered[1:] if np.linalg.norm(path[-1] - best[-1]) > 0.7)
    return best, other


def project(x, y, z):
    return np.stack((x, 0.79 * y, 1.22 * z), axis=-1) @ CAMERA


def draw_path(axis, points, color, width, zorder, *, markers=True):
    x, y = points.T
    horizontal, vertical, _ = project(x, y, loss(x, y) + 0.022).T
    line, = axis.plot(horizontal, vertical, color=color, linewidth=width, zorder=zorder)
    line.set_path_effects([effects.withStroke(linewidth=width + 1.35, foreground="white")])
    if markers:
        axis.scatter(horizontal[0], vertical[0], s=28, facecolors="white", edgecolors=color,
                     linewidths=1.2, zorder=zorder + 1)
        axis.scatter(horizontal[-1], vertical[-1], s=16, color=color, edgecolors="white",
                     linewidths=0.55, zorder=zorder + 1)


def draw_surface(axis, grid):
    x, y, z = grid
    vertices = project(x, y, z)
    quadrilaterals = np.stack(
        (vertices[:-1, :-1], vertices[:-1, 1:], vertices[1:, 1:], vertices[1:, :-1]), axis=2,
    ).reshape(-1, 4, 3)
    order = np.argsort(quadrilaterals[..., 2].mean(axis=1))
    center_z = (z[:-1, :-1] + z[:-1, 1:] + z[1:, 1:] + z[1:, :-1]).ravel() / 4
    stone = LinearSegmentedColormap.from_list("stone", ["#aa9598", "#d9cccb", "#f4eeea"])
    colors = stone((center_z - z.min()) / np.ptp(z))
    mesh = PolyCollection(quadrilaterals[order, :, :2], facecolors=colors[order],
                          edgecolors="face", linewidth=0.24, zorder=1)
    axis.add_collection(mesh)
    for grid_lines in (vertices[::8], vertices.swapaxes(0, 1)[::9]):
        for line in grid_lines:
            axis.plot(line[:, 0], line[:, 1], color="#7f686b", linewidth=0.38, alpha=0.30, zorder=2)
    axis.set(xlim=(vertices[..., 0].min() - 0.12, vertices[..., 0].max() + 0.12),
             ylim=(vertices[..., 1].min() - 0.11, vertices[..., 1].max() + 0.11))
    axis.set_aspect("equal")
    axis.set_axis_off()


def main():
    paths = [descend(start) for start in STARTS]
    for points in paths:
        assert np.all(np.diff(loss(*points.T)) <= 1e-12)
    pair = select_lineages(paths)
    assert np.linalg.norm(pair[0][-1] - pair[1][-1]) > 0.7
    x, y = np.meshgrid(np.linspace(-3.35, 3.35, 93), np.linspace(-1.87, 1.87, 69))
    grid = x, y, loss(x, y)

    plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
    figure = plt.figure(figsize=(11.2, 2.68), facecolor="white")
    left = figure.add_axes([0.025, 0.12, 0.45, 0.76])
    right = figure.add_axes([0.525, 0.12, 0.45, 0.76])
    for axis in (left, right):
        draw_surface(axis, grid)

    for path in paths:
        draw_path(left, path[:TRIAL_STEPS + 1], AUDITION, 1.6, 4)
        draw_path(right, path[:TRIAL_STEPS + 1], FADED, 1.15, 4, markers=False)
    for path in pair:
        draw_path(right, path, CARMINE, 2.5, 6)
        x_end, y_end = path[-1]
        horizontal, vertical, _ = project(x_end, y_end, loss(x_end, y_end) + 0.022)
        right.scatter(horizontal, vertical, s=48, marker="D", color=CARMINE,
                      edgecolors="white", linewidths=0.85, zorder=8)

    figure.text(0.25, 0.93, "Audition starts across basins", ha="center",
                va="center", fontsize=14, weight="bold", color=INK)
    figure.text(0.75, 0.93, "Refine the selected lineages", ha="center",
                va="center", fontsize=14, weight="bold", color=INK)
    figure.text(0.5, 0.038,
                "Illustrative loss landscape. Height shows loss. Open circles mark starts and red paths show retained lineages.",
                ha="center", va="center", fontsize=10, color=INK)

    HERE = Path(__file__).resolve().parent
    path = HERE / "search-landscape"
    figure.savefig(path.with_suffix(".pdf"))
    figure.savefig(path.with_suffix(".png"), dpi=235)
    plt.close(figure)


if __name__ == "__main__":
    main()
