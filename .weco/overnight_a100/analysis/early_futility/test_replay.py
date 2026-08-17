import json
from pathlib import Path

from replay import build_report, render_markdown


def _write_result(
    results: Path,
    experiment: str,
    seed: int,
    arm: str,
    prefix_loss: float,
    final_loss: float,
) -> None:
    path = results / f"topology{seed}" / f"arm-{arm}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "experiment": experiment,
                "topology_seed": seed,
                "arm": arm,
                "base_hash": f"base-{seed}",
                "budget_seconds": 600,
                "best_feasible_loss": final_loss,
                "feasible_loss_curve": {
                    "0.25": prefix_loss,
                    "0.50": prefix_loss,
                    "0.75": prefix_loss,
                    "1.00": final_loss,
                },
                "diagnostic_trace": [],
            },
            sort_keys=True,
        )
    )


def _write_campaign(
    root: Path,
    experiment: str,
    seeds: tuple[int, ...],
    *,
    winner: bool,
) -> None:
    results = root / experiment.lower() / "results"
    control_losses = {}
    candidate_losses = {}
    for seed in seeds:
        candidate = 1.0 if winner else 3.0
        _write_result(results, experiment, seed, "control", 2.0, 2.0)
        _write_result(results, experiment, seed, "candidate", candidate, candidate)
        control_losses[str(seed)] = 2.0
        candidate_losses[str(seed)] = candidate
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": experiment,
                "control": "control",
                "candidate": "candidate",
                "losses": {"control": control_losses, "candidate": candidate_losses},
                "gate": {"passed": winner},
            },
            sort_keys=True,
        )
    )


def _corpus(root: Path) -> Path:
    _write_campaign(root, "EXP-101-winner", (1, 2, 3), winner=True)
    _write_campaign(root, "EXP-102-loser", (4, 5, 6), winner=False)
    _write_campaign(root, "EXP-047-sealed", tuple(range(10, 20)), winner=True)
    excluded = root / "exp103_three_arm" / "results"
    excluded.mkdir(parents=True)
    (excluded / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-103-three-arm",
                "losses": {"a": {"1": 1}, "b": {"1": 2}, "c": {"1": 3}},
                "gate": {"passed": False},
            }
        )
    )
    return root


def test_report_is_byte_deterministic(tmp_path):
    root = _corpus(tmp_path)

    first = json.dumps(build_report(root), sort_keys=True, indent=2) + "\n"
    second = json.dumps(build_report(root), sort_keys=True, indent=2) + "\n"

    assert first == second


def test_report_carries_decisions_hashes_exclusions_and_costs(tmp_path):
    report = build_report(_corpus(tmp_path))

    assert [row["experiment"] for row in report["sources"]] == [
        "EXP-047-sealed",
        "EXP-101-winner",
        "EXP-102-loser",
    ]
    assert report["exclusions"][0]["reason"] == "unsupported-three-arm-gate"
    assert all(len(row["gate_sha256"]) == 64 for row in report["sources"])
    assert report["selected_checkpoint"] == {"mode": "coarse", "fraction": 0.25}
    decisions = report["coarse"]["checkpoints"][0]["decisions"]
    assert {row["experiment"]: row["decision"] for row in decisions} == {
        "EXP-047-sealed": "continue",
        "EXP-101-winner": "continue",
        "EXP-102-loser": "reject",
    }
    assert report["cost_table"][0]["full_usd"] == 5.3
    assert report["cost_table"][0]["screen_usd"] == 1.325
    assert report["selected_validation"]["final_winners"] == 2
    assert report["zero_false_rejection_upper_95"] > 0.7
    assert report["sealed_transfer"]["decision"] == "continue"
    assert len(report["sealed_evaluations"]) == 3


def test_markdown_states_short_run_is_rejection_only(tmp_path):
    markdown = render_markdown(build_report(_corpus(tmp_path)))

    assert "qualified" in markdown
    assert "rejection-only" in markdown
    assert "never promotion evidence" in markdown
    assert "Sealed EXP-047 decision: continue" in markdown
