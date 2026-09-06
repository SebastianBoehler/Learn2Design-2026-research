"""Summarize and plot EXP-079 dynamic action-response trajectories."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

from lab.campaigns.durable_json import write_json_durable


START_ORDER = (
    "current", "archive", "rescue", "archive-rescue-midpoint", "balanced-interior"
)
LABELS = {
    "current": "Current",
    "archive": "Archive",
    "rescue": "Rescue",
    "archive-rescue-midpoint": "A/R midpoint",
    "balanced-interior": "Balanced interior",
}
COLORS = {
    "current": "#0072B2",
    "archive": "#E69F00",
    "rescue": "#009E73",
    "archive-rescue-midpoint": "#CC79A7",
    "balanced-interior": "#D55E00",
}


def summarize_topology(topology_seed: int, rows: list[dict]) -> dict:
    initially_feasible = [row for row in rows if row["start_features"]["feasible"]]
    dynamically_feasible = [row for row in rows if row["best_feasible_loss"] is not None]
    static_winner = min(initially_feasible,
                        key=lambda row: row["start_features"]["loss"])["start_name"]
    dynamic_winner = min(dynamically_feasible,
                         key=lambda row: row["best_feasible_loss"])["start_name"]
    recovered = [row["start_name"] for row in dynamically_feasible
                 if not row["start_features"]["feasible"]]
    never_feasible = [row["start_name"] for row in rows
                      if row["best_feasible_loss"] is None]
    return {
        "topology_seed": topology_seed,
        "static_winner": static_winner,
        "dynamic_winner": dynamic_winner,
        "static_dynamic_match": static_winner == dynamic_winner,
        "dynamic_winner_loss": min(row["best_feasible_loss"]
                                   for row in dynamically_feasible),
        "initially_feasible_count": len(initially_feasible),
        "feasibility_recovery_count": len(recovered),
        "recovered": recovered,
        "never_feasible": never_feasible,
        "starts": [{
            "start_name": row["start_name"],
            "start_loss": row["start_features"]["loss"],
            "start_feasible": row["start_features"]["feasible"],
            "best_feasible_loss": row["best_feasible_loss"],
            "time_to_first_feasible_seconds": row["time_to_first_feasible_seconds"],
            "eval_count": row["eval_count"],
        } for row in rows],
    }


def load_rows(results: Path) -> dict[int, list[dict]]:
    grouped: dict[int, list[dict]] = {}
    for topology in range(173, 178):
        root = results / f"topology{topology}" / "optimizer65101"
        rows = [json.loads((root / f"{start}.json").read_text()) for start in START_ORDER]
        if any(row.get("status") != "success" for row in rows):
            raise RuntimeError(f"topology {topology} does not have five successful rows")
        grouped[topology] = rows
    return grouped


def build_summary(grouped: dict[int, list[dict]]) -> dict:
    topologies = [summarize_topology(seed, rows) for seed, rows in grouped.items()]
    winners = Counter(row["dynamic_winner"] for row in topologies)
    return {
        "schema_version": 1,
        "experiment": "EXP-079-dynamic-action-response",
        "topologies": topologies,
        "aggregate": {
            "static_dynamic_matches": sum(row["static_dynamic_match"] for row in topologies),
            "topology_count": len(topologies),
            "dynamic_winner_counts": dict(winners),
            "initially_feasible_starts": sum(row["initially_feasible_count"] for row in topologies),
            "recovered_starts": sum(row["feasibility_recovery_count"] for row in topologies),
            "never_feasible_starts": sum(len(row["never_feasible"]) for row in topologies),
            "total_eval_count": sum(row["eval_count"] for rows in grouped.values() for row in rows),
            "total_scored_seconds": sum(row["scored_seconds"] for rows in grouped.values()
                                          for row in rows),
        },
    }


def build_plot(grouped: dict[int, list[dict]], summaries: list[dict], destination: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5), constrained_layout=True)
    for ax, (topology, rows), summary in zip(axes.flat, grouped.items(), summaries, strict=False):
        winner = summary["dynamic_winner"]
        for row in rows:
            name = row["start_name"]
            x = [item["elapsed_seconds"] for item in row["trace"]]
            y = [item["best_feasible_loss"] for item in row["trace"]]
            ax.plot(x, y, color=COLORS[name], label=LABELS[name],
                    linewidth=2.6 if name == winner else 1.25,
                    alpha=1.0 if name == winner else 0.75)
        ax.set_title(f"Topology {topology} · winner: {LABELS[winner]}", fontsize=10)
        ax.set_xlabel("Scored seconds")
        ax.set_ylabel("Best feasible loss")
        ax.grid(alpha=0.2)
    aggregate = {
        "matches": sum(row["static_dynamic_match"] for row in summaries),
        "recovered": sum(row["feasibility_recovery_count"] for row in summaries),
        "never": sum(len(row["never_feasible"]) for row in summaries),
    }
    axes.flat[5].axis("off")
    axes.flat[5].text(0.08, 0.82, "What changed after 90 s", fontsize=14, weight="bold",
                      transform=axes.flat[5].transAxes)
    axes.flat[5].text(
        0.08, 0.48,
        f"Static winner matched dynamic: {aggregate['matches']}/5\n"
        f"Initially infeasible but recovered: {aggregate['recovered']}/25\n"
        f"Never became feasible: {aggregate['never']}/25",
        fontsize=12, linespacing=1.6, transform=axes.flat[5].transAxes,
    )
    handles, labels = axes.flat[0].get_legend_handles_labels()
    axes.flat[5].legend(handles, labels, loc="lower left", bbox_to_anchor=(0.06, 0.02),
                        ncols=2, frameon=False)
    fig.suptitle("EXP-079: identical optimizer, different action-aligned starts", weight="bold")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=220, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--plot", type=Path, required=True)
    args = parser.parse_args()
    grouped = load_rows(args.results)
    summary = build_summary(grouped)
    write_json_durable(args.summary, summary)
    build_plot(grouped, summary["topologies"], args.plot)


if __name__ == "__main__":
    main()
