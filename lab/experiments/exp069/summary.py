"""Independent EXP-069 action-viability gate reconstruction."""

from __future__ import annotations

import json
from pathlib import Path
import statistics

from lab.active_trajectory.protocol import ACTIONS, ARCHIVE_RESET

from .protocol import EXPERIMENT, TOPOLOGY_SEEDS
from .validation import validate_campaign_rows


def summarize_campaign(prefixes: list[dict], tails: list[dict]) -> dict[str, object]:
    validate_campaign_rows(prefixes, tails)
    by_key = {(row["topology_seed"], row["arm"]): row for row in tails}
    actions: dict[str, dict[str, object]] = {}
    retained: list[str] = []
    for arm in ACTIONS:
        if arm == ARCHIVE_RESET:
            continue
        deltas = [
            float(by_key[(seed, arm)]["best_feasible_loss"])
            - float(by_key[(seed, ARCHIVE_RESET)]["best_feasible_loss"])
            for seed in TOPOLOGY_SEEDS
        ]
        wins = sum(delta < 0 for delta in deltas)
        if wins >= 5:
            retained.append(arm)
        actions[arm] = {
            "wins_vs_archive_reset": wins,
            "mean_delta": statistics.fmean(deltas),
            "median_delta": statistics.median(deltas),
            "maximum_regression": max(deltas),
            "deltas": deltas,
            "retained": wins >= 5,
        }
    return {
        "schema_version": 1,
        "experiment": EXPERIMENT,
        "topology_count": len(TOPOLOGY_SEEDS),
        "fallback_action": ARCHIVE_RESET,
        "action_reports": actions,
        "retained_learned_actions": retained,
        "fit_generator_authorized": bool(retained),
        "submission_change_authorized": False,
    }


def _load(root: Path) -> tuple[list[dict], list[dict]]:
    prefixes, tails = [], []
    for path in sorted((root / "results").glob("topology*/optimizer*/prefix.json")):
        prefixes.append(json.loads(path.read_text(encoding="utf-8")))
    for path in sorted((root / "results").glob("topology*/optimizer*/tail-*.json")):
        tails.append(json.loads(path.read_text(encoding="utf-8")))
    return prefixes, tails


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    prefixes, tails = _load(args.root)
    print(json.dumps(summarize_campaign(prefixes, tails), allow_nan=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

