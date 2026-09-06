from lab.analysis.exp079 import summarize_topology


def _row(name: str, start_loss: float, start_feasible: bool,
         best_loss: float | None) -> dict:
    return {
        "start_name": name,
        "start_features": {"loss": start_loss, "feasible": start_feasible},
        "best_feasible_loss": best_loss,
        "time_to_first_feasible_seconds": None if best_loss is None else 1.0,
        "eval_count": 10,
        "trace": [],
    }


def test_summary_separates_static_and_dynamic_winners() -> None:
    rows = [
        _row("current", 2.0, True, 0.5),
        _row("archive", 1.0, True, 0.8),
        _row("rescue", 0.5, False, None),
    ]

    summary = summarize_topology(173, rows)

    assert summary["static_winner"] == "archive"
    assert summary["dynamic_winner"] == "current"
    assert summary["feasibility_recovery_count"] == 0
    assert summary["never_feasible"] == ["rescue"]
