"""Descriptive prospective selector report for EXP-055."""

from __future__ import annotations

import json
import statistics

from .identity import require_expected_fingerprint, write_json
from .protocol import ARCHIVE_RESET, CONTINUE, EXPERIMENT, TOPOLOGY_SEEDS
from .runner import RESULTS, prefix_path, tail_path


def build_report(prefixes: dict[int, dict], rows: dict[str, dict[int, dict]], source: str) -> dict:
    pairs = []
    for seed in TOPOLOGY_SEEDS:
        archive = rows[ARCHIVE_RESET][seed]
        continuation = rows[CONTINUE][seed]
        for row in (archive, continuation):
            if row["campaign_source_fingerprint"] != source:
                raise RuntimeError(f"source fingerprint mismatch for topology {seed}")
        if archive["fork_state_fingerprint"] != continuation["fork_state_fingerprint"]:
            raise RuntimeError(f"shared fork fingerprint mismatch for topology {seed}")
        selector = prefixes[seed]["selector_action"]
        losses = {
            ARCHIVE_RESET: float(archive["best_feasible_loss"]),
            CONTINUE: float(continuation["best_feasible_loss"]),
        }
        oracle = min(losses.values())
        pairs.append({
            "topology_seed": seed,
            "archive_loss": losses[ARCHIVE_RESET],
            "continue_loss": losses[CONTINUE],
            "archive_minus_continue": losses[ARCHIVE_RESET] - losses[CONTINUE],
            "selector_action": selector,
            "selector_loss": losses[selector],
            "oracle_loss": oracle,
            "selector_regret": losses[selector] - oracle,
            "selector_correct": losses[selector] == oracle,
            "fork_features": prefixes[seed]["fork_features"],
        })
    selector_losses = [row["selector_loss"] for row in pairs]
    return {
        "experiment": EXPERIMENT,
        "campaign_source_fingerprint": source,
        "analysis_class": "prospective-descriptive-no-promotion",
        "submission_change_authorized": False,
        "pairs": pairs,
        "summary": {
            "archive_win_count": sum(row["archive_minus_continue"] < 0 for row in pairs),
            "selector_correct_count": sum(row["selector_correct"] for row in pairs),
            "selector_mean_loss": statistics.fmean(selector_losses),
            "always_archive_mean_loss": statistics.fmean(row["archive_loss"] for row in pairs),
            "always_continue_mean_loss": statistics.fmean(row["continue_loss"] for row in pairs),
            "selector_mean_regret": statistics.fmean(row["selector_regret"] for row in pairs),
            "selector_max_regret": max(row["selector_regret"] for row in pairs),
        },
    }


def main() -> None:
    source = require_expected_fingerprint()
    prefixes = {seed: json.loads(prefix_path(seed).read_text()) for seed in TOPOLOGY_SEEDS}
    rows = {
        arm: {seed: json.loads(tail_path(seed, arm).read_text()) for seed in TOPOLOGY_SEEDS}
        for arm in (ARCHIVE_RESET, CONTINUE)
    }
    report = build_report(prefixes, rows, source)
    write_json(RESULTS / "gate_report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
