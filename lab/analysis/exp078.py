"""Summarize and plot EXP-078 action-aligned landscape rows."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from lab.campaigns.durable_json import write_json_durable


HISTORICAL_WINNERS = {173: "archive", 174: "rescue", 175: "archive",
                      176: "rescue", 177: "tie"}


def summarize_topology(row: dict) -> dict:
    observations = row["observations"]
    feasible = [item for item in observations if item["feasible"]]
    best = min(feasible, key=lambda item: item["loss"]) if feasible else None
    return {
        "topology_seed": row["topology_seed"],
        "status": row["status"],
        "center_replay_passed": row.get("independent_center_replay") is not None,
        "landscape_evaluations": len(observations),
        "feasible_points": len(feasible),
        "best_feasible": None if best is None else {
            key: best[key] for key in
            ("alpha_archive", "beta_rescue", "weight_current", "loss", "delta_from_center")
        },
    }


def _coordinates(observations: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    alpha = np.asarray([item["alpha_archive"] for item in observations])
    beta = np.asarray([item["beta_rescue"] for item in observations])
    return alpha + 0.5 * beta, math.sqrt(3) * beta / 2


def _panel(ax, observations: list[dict], title: str, limit: float):
    x, y = _coordinates(observations)
    delta = np.asarray([item["delta_from_center"] for item in observations])
    feasible = np.asarray([item["feasible"] for item in observations])
    scatter = ax.scatter(x, y, c=delta, cmap="coolwarm", vmin=-limit, vmax=limit,
                         s=70, edgecolors=np.where(feasible, "black", "white"), linewidths=1.5)
    ax.plot([0, 1, 0.5, 0], [0, 0, math.sqrt(3) / 2, 0], color="#555", lw=1)
    ax.text(-0.03, -0.06, "C", weight="bold")
    ax.text(1.01, -0.06, "A", weight="bold")
    ax.text(0.5, math.sqrt(3) / 2 + 0.04, "R", ha="center", weight="bold")
    ax.set_title(title, fontsize=10)
    ax.set_aspect("equal")
    ax.axis("off")
    return scatter


def build_plot(rows: list[dict], destination: Path) -> None:
    limit = max(abs(item["delta_from_center"]) for row in rows for item in row["observations"])
    fig, axes = plt.subplots(2, 3, figsize=(11, 7), constrained_layout=True)
    scatter = None
    for ax, row in zip(axes.flat[:5], rows, strict=True):
        seed = row["topology_seed"]
        scatter = _panel(ax, row["observations"],
                         f"Topology {seed} · historical winner: {HISTORICAL_WINNERS[seed]}", limit)
    pooled = []
    for index in range(15):
        items = [row["observations"][index] for row in rows]
        pooled.append(items[0] | {
            "delta_from_center": float(np.mean([item["delta_from_center"] for item in items])),
            "feasible": all(item["feasible"] for item in items),
        })
    scatter = _panel(axes.flat[5], pooled, "Pooled mean · black edge = feasible on all 5", limit)
    fig.colorbar(scatter, ax=axes, label="Loss minus topology center (lower is better)", shrink=0.8)
    fig.suptitle("EXP-078 action-aligned landscapes (C=current, A=archive, R=rescue)", weight="bold")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=220, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--plot", type=Path, required=True)
    args = parser.parse_args()
    paths = sorted(args.results.glob("topology*/optimizer65101/landscape.json"))
    rows = [json.loads(path.read_text()) for path in paths]
    if len(rows) != 5 or any(row.get("status") != "success" for row in rows):
        raise RuntimeError("EXP-078 requires five successful topology rows")
    summaries = [summarize_topology(row) for row in rows]
    write_json_durable(args.summary, {"schema_version": 1, "topologies": summaries,
                                      "total_scored_evaluations": sum(1 + len(row["observations"]) for row in rows)})
    build_plot(rows, args.plot)


if __name__ == "__main__":
    main()
