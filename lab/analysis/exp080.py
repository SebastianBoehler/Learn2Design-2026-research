"""Paired action-regret analysis for EXP-080."""

from __future__ import annotations

from statistics import mean

from lab.experiments.exp080.protocol import ACTIONS, STATE_MODES, TOPOLOGY_SEEDS


def summarize_rows(rows: list[dict]) -> dict:
    expected = {
        (topology, action, state_mode)
        for topology in TOPOLOGY_SEEDS
        for state_mode in STATE_MODES
        for action in ACTIONS
    }
    indexed = {
        (row["topology_seed"], row["action"], row["state_mode"]): row for row in rows
    }
    if set(indexed) != expected or len(rows) != len(expected):
        raise ValueError("EXP-080 summary requires the exact eight-task matrix")
    if any(row.get("status") != "success" for row in rows):
        raise ValueError("EXP-080 summary requires successful rows")
    topologies = []
    for topology in TOPOLOGY_SEEDS:
        losses = {
            state_mode: {
                action: float(indexed[(topology, action, state_mode)]["best_feasible_loss"])
                for action in ACTIONS
            }
            for state_mode in STATE_MODES
        }
        reset_regret = losses["reset"]["rescue"] - losses["reset"]["archive"]
        retained_regret = losses["retained"]["rescue"] - losses["retained"]["archive"]
        winners = {
            state: min(values, key=values.get) for state, values in losses.items()
        }
        topologies.append({
            "topology_seed": topology,
            "losses": losses,
            "winners": winners,
            "reset_action_regret": reset_regret,
            "retained_action_regret": retained_regret,
            "state_action_interaction": retained_regret - reset_regret,
            "state_flipped_action_winner": winners["reset"] != winners["retained"],
        })
    return {
        "schema_version": 1,
        "experiment": "EXP-080-state-retention-interaction",
        "topologies": topologies,
        "reset_rescue_ordering_reproduced": all(
            row["reset_action_regret"] < 0 for row in topologies
        ),
        "state_flipped_action_winner": any(
            row["state_flipped_action_winner"] for row in topologies
        ),
        "mean_state_action_interaction": mean(
            row["state_action_interaction"] for row in topologies
        ),
    }
