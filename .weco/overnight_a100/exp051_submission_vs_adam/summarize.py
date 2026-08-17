"""Build the final challenge-aligned EXP-051 gate report."""

from __future__ import annotations

import json
import statistics

from gate import evaluate_deltas
from prefix_analysis import summarize_prefix_transfer
from protocol import CANDIDATE, CHECKPOINT_FRACTIONS, CONTROL, TOPOLOGY_SEEDS
from runner import RESULTS, output_path, require_expected_fingerprint, write_json_durable


def build_report(control: dict[int, dict], candidate: dict[int, dict], fingerprint: str) -> dict:
    pairs = []
    for seed in TOPOLOGY_SEEDS:
        left = control[seed]
        right = candidate[seed]
        control_loss = float(left["best_feasible_loss"])
        candidate_loss = float(right["best_feasible_loss"])
        prefix_deltas = {
            f"{fraction:.2f}": float(right["feasible_loss_curve"][f"{fraction:.2f}"])
            - float(left["feasible_loss_curve"][f"{fraction:.2f}"])
            for fraction in CHECKPOINT_FRACTIONS[:-1]
        }
        pairs.append(
            {
                "topology_seed": seed,
                "control_loss": control_loss,
                "candidate_loss": candidate_loss,
                "final_delta": candidate_loss - control_loss,
                "prefix_deltas": prefix_deltas,
            }
        )
    gate = evaluate_deltas([pair["final_delta"] for pair in pairs])
    gate.update(
        {
            "control_mean": statistics.fmean(pair["control_loss"] for pair in pairs),
            "candidate_mean": statistics.fmean(pair["candidate_loss"] for pair in pairs),
        }
    )
    return {
        "experiment": "EXP-051-submission-vs-adam",
        "campaign_source_fingerprint": fingerprint,
        "pairs": pairs,
        "gate": gate,
        "prefix_transfer": summarize_prefix_transfer(pairs),
    }


def main() -> None:
    fingerprint = require_expected_fingerprint()
    arms = {}
    for arm in (CONTROL, CANDIDATE):
        rows = {}
        for seed in TOPOLOGY_SEEDS:
            path = output_path(seed, arm)
            rows[seed] = json.loads(path.read_text(encoding="utf-8"))
            if rows[seed].get("status") != "success":
                raise RuntimeError(f"incomplete result: {path}")
        arms[arm] = rows
    report = build_report(arms[CONTROL], arms[CANDIDATE], fingerprint)
    write_json_durable(RESULTS / "gate_report.json", report)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
