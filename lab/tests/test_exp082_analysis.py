from lab.experiments.exp082 import protocol
from lab.experiments.exp082.analysis import summarize_short, summarize_stage_a


SOURCE = "b" * 64


def _row(task: tuple[int, int, int], delta: float, contribution: bool) -> dict:
    topology, optimizer_seed, replicate = task
    return {
        "status": "success",
        "experiment": protocol.EXPERIMENT,
        "task_id": protocol.pair_id(*task),
        "topology_seed": topology,
        "optimizer_seed": optimizer_seed,
        "replicate": replicate,
        "campaign_source_fingerprint": SOURCE,
        "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
        "control_best_feasible_loss": 2.0,
        "relay_best_feasible_loss": 2.0 + delta,
        "relay_minus_control": delta,
        "relay_new_feasible_best": contribution,
    }


def test_stage_a_only_stops_when_all_pairs_lose_without_relay_contribution() -> None:
    stopped = [_row(task, 0.1, False) for task in protocol.stage_a_matrix()]
    assert summarize_stage_a(stopped, SOURCE)["continue_campaign"] is False
    stopped[0] = _row(protocol.stage_a_matrix()[0], 0.1, True)
    assert summarize_stage_a(stopped, SOURCE)["continue_campaign"] is True


def test_four_hour_transfer_depends_on_mechanism_not_runtime_fingerprint() -> None:
    rows = [_row(task, 0.2, False) for task in protocol.short_matrix()]
    rows[-1] = _row(protocol.short_matrix()[-1], 0.2, True)
    rows[0]["runtime_fingerprint"] = "allocation-a"
    rows[1]["runtime_fingerprint"] = "allocation-b"
    summary = summarize_short(rows, SOURCE)
    assert summary["stage_c_eligible"] is True
    assert summary["decision"] == "run_four_hour_transfer"
