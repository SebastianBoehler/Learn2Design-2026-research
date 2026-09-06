from lab.analysis.exp080 import summarize_rows


def _row(topology: int, action: str, state_mode: str, loss: float) -> dict:
    return {
        "topology_seed": topology,
        "action": action,
        "state_mode": state_mode,
        "status": "success",
        "best_feasible_loss": loss,
    }


def test_summary_reports_paired_action_regret_interaction() -> None:
    rows = [
        _row(174, "archive", "reset", 4.0),
        _row(174, "rescue", "reset", 3.0),
        _row(174, "archive", "retained", 3.5),
        _row(174, "rescue", "retained", 4.0),
        _row(176, "archive", "reset", 3.0),
        _row(176, "rescue", "reset", 2.5),
        _row(176, "archive", "retained", 2.8),
        _row(176, "rescue", "retained", 2.6),
    ]

    summary = summarize_rows(rows)

    assert summary["topologies"][0]["reset_action_regret"] == -1.0
    assert summary["topologies"][0]["retained_action_regret"] == 0.5
    assert summary["topologies"][0]["state_action_interaction"] == 1.5
    assert summary["reset_rescue_ordering_reproduced"] is True
    assert summary["state_flipped_action_winner"] is True
