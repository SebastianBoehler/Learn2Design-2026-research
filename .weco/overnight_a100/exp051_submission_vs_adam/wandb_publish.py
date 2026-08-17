"""Publish completed arm evidence after the strict scored clock has stopped."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def build_payload(row: dict) -> dict:
    curve = row["feasible_loss_curve"]
    history = [
        {"budget_fraction": float(fraction), "best_feasible_loss": value}
        for fraction, value in sorted(curve.items(), key=lambda item: float(item[0]))
    ]
    return {
        "config": {
            key: row[key]
            for key in ("experiment", "topology_seed", "optimizer_seed", "arm", "budget_seconds")
        },
        "summary": {
            key: row[key]
            for key in ("best_feasible_loss", "scored_seconds", "eval_count", "feasible_fraction")
        }
        | {"publication_phase": "post_score"},
        "history": history,
    }


def publish_result(row: dict, result_path: Path) -> str:
    import wandb

    payload = build_payload(row)
    run = wandb.init(
        project="learn2design-2026",
        group="EXP-051-submission-vs-adam",
        job_type="strict-clock-arm",
        name=f"exp051-t{row['topology_seed']}-{row['arm']}",
        config=payload["config"],
        reinit=True,
        settings=wandb.Settings(silent=True),
    )
    for item in payload["history"]:
        run.log(item)
    run.summary.update(payload["summary"])
    artifact = wandb.Artifact(run.name, type="exp051-arm-evidence")
    artifact.add_file(str(result_path))
    run.log_artifact(artifact)
    run.finish()
    return run.id


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    row = json.loads(args.result.read_text(encoding="utf-8"))
    print(publish_result(row, args.result), flush=True)


if __name__ == "__main__":
    main()
