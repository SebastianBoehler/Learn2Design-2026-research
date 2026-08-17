import json
from pathlib import Path

from ingest import discover_campaigns
from models import GateRule


def _write_result(
    root: Path,
    *,
    seed: int,
    arm: str,
    loss: float,
    base_hash: str = "paired-base",
) -> Path:
    path = root / f"topology{seed}" / f"arm-{arm}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "experiment": "fixture",
                "topology_seed": seed,
                "arm": arm,
                "base_hash": base_hash,
                "budget_seconds": 600,
                "best_feasible_loss": loss,
                "feasible_loss_curve": {
                    "0.25": loss + 3.0,
                    "0.50": loss + 2.0,
                    "0.75": loss + 1.0,
                    "1.00": loss,
                },
                "diagnostic_trace": [],
            }
        )
    )
    return path


def test_discovers_two_arm_campaign_and_preserves_rule(tmp_path):
    results = tmp_path / "exp048_dynamic_archive_timing" / "results"
    _write_result(results, seed=1, arm="fixed", loss=3.0)
    _write_result(results, seed=1, arm="dynamic", loss=2.0)
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-048-dynamic-archive-timing",
                "control": "fixed",
                "candidate": "dynamic",
                "losses": {"fixed": {"1": 3.0}, "dynamic": {"1": 2.0}},
                "gate": {"passed": True},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path, sealed_experiment="EXP-047")

    assert exclusions == []
    assert campaigns[0].rule == GateRule(required_wins=2, mean_margin=-0.05)
    assert campaigns[0].pairs[0].final_delta == -1.0
    assert campaigns[0].pairs[0].control.sha256 != campaigns[0].pairs[0].candidate.sha256


def test_pair_schema_matches_control_and_candidate_losses(tmp_path):
    results = tmp_path / "exp046_archive_reanchor" / "results"
    _write_result(results, seed=2, arm="moment-reset", loss=4.0)
    _write_result(results, seed=2, arm="archive-reset", loss=1.5)
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-046-archive-reanchor-screen",
                "pairs": [
                    {
                        "topology_seed": 2,
                        "control_loss": 4.0,
                        "candidate_loss": 1.5,
                        "delta": -2.5,
                    }
                ],
                "gate": {"passed": True},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path)

    assert exclusions == []
    pair = campaigns[0].pairs[0]
    assert pair.control.arm == "moment-reset"
    assert pair.candidate.arm == "archive-reset"
    assert campaigns[0].rule == GateRule(required_wins=2, mean_margin=-0.05)


def test_unsupported_three_arm_gate_is_explicitly_excluded(tmp_path):
    results = tmp_path / "exp030_common_state_reset" / "results"
    results.mkdir(parents=True)
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-030A-common-state-reset-causal-fork",
                "losses": {
                    "continuation-a": {"1": 2.0},
                    "continuation-a2": {"1": 2.2},
                    "full-reset": {"1": 1.5},
                },
                "gate": {"passed": True},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path)

    assert campaigns == []
    assert exclusions[0].reason == "unsupported-three-arm-gate"


def test_malformed_result_is_excluded_instead_of_coerced(tmp_path):
    results = tmp_path / "exp043_second_reset_ablation" / "results"
    _write_result(results, seed=3, arm="control", loss=2.0)
    candidate = _write_result(results, seed=3, arm="candidate", loss=1.0)
    data = json.loads(candidate.read_text())
    data["best_feasible_loss"] = "1.0"
    candidate.write_text(json.dumps(data))
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-043-second-reset-ablation",
                "losses": {"control": {"3": 2.0}, "candidate": {"3": 1.0}},
                "gate": {"passed": True},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path)

    assert campaigns == []
    assert exclusions[0].reason == "invalid-result"
    assert "finite numeric best_feasible_loss" in exclusions[0].detail


def test_missing_prefix_feasibility_is_preserved_as_missing(tmp_path):
    results = tmp_path / "exp048_dynamic_archive_timing" / "results"
    control = _write_result(results, seed=8, arm="fixed", loss=3.0)
    candidate = _write_result(results, seed=8, arm="dynamic", loss=2.0)
    for path in (control, candidate):
        data = json.loads(path.read_text())
        data["feasible_loss_curve"]["0.25"] = None
        path.write_text(json.dumps(data))
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-048-dynamic-archive-timing",
                "control": "fixed",
                "candidate": "dynamic",
                "losses": {"fixed": {"8": 3.0}, "dynamic": {"8": 2.0}},
                "gate": {"passed": True},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path)

    assert exclusions == []
    assert campaigns[0].pairs[0].control.coarse_curve[0.25] is None


def test_base_hash_mismatch_excludes_complete_gate(tmp_path):
    results = tmp_path / "exp043_second_reset_ablation" / "results"
    _write_result(results, seed=4, arm="control", loss=2.0, base_hash="left")
    _write_result(results, seed=4, arm="candidate", loss=1.0, base_hash="right")
    (results / "gate_report.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-043-second-reset-ablation",
                "losses": {"control": {"4": 2.0}, "candidate": {"4": 1.0}},
                "gate": {"passed": True},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path)

    assert campaigns == []
    assert exclusions[0].reason == "pair-identity-mismatch"


def test_early_stop_gate_is_an_explicit_incomplete_exclusion(tmp_path):
    results = tmp_path / "exp039_pool_commit" / "results"
    results.mkdir(parents=True)
    (results / "gate_report_early_stop.json").write_text(
        json.dumps(
            {
                "experiment": "EXP-039-pool-commit",
                "losses": {"control": {"1": 2.0}, "candidate": {"1": 3.0}},
                "gate": {"passed": False},
            }
        )
    )

    campaigns, exclusions = discover_campaigns(tmp_path)

    assert campaigns == []
    assert exclusions[0].reason == "incomplete-gate"
