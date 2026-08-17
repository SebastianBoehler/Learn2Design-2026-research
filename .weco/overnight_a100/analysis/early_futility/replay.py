"""Build deterministic machine-readable and scientific futility replay reports."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict
from pathlib import Path

from futility import select_checkpoint, zero_failure_upper_95
from ingest import discover_campaigns
from models import Campaign, Exclusion


COARSE_FRACTIONS = (0.25, 0.50, 0.75)
FINE_FRACTIONS = (0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80)


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _source(campaign: Campaign, root: Path) -> dict[str, object]:
    runs = {}
    for pair in campaign.pairs:
        for run in (pair.control, pair.candidate):
            runs[_relative(run.path, root)] = run.sha256
    return {
        "experiment": campaign.experiment,
        "gate_path": _relative(campaign.gate_path, root),
        "gate_sha256": campaign.gate_sha256,
        "passed": campaign.passed,
        "sealed": campaign.sealed,
        "pair_count": len(campaign.pairs),
        "rule": asdict(campaign.rule),
        "result_sha256": [
            {"path": path, "sha256": digest} for path, digest in sorted(runs.items())
        ],
    }


def _exclusion(row: Exclusion, root: Path) -> dict[str, object]:
    return {
        "experiment": row.experiment,
        "path": _relative(row.path, root),
        "reason": row.reason,
        "detail": row.detail,
    }


def _selection(raw: dict[str, object]) -> dict[str, object]:
    checkpoints = []
    for checkpoint in raw["checkpoints"]:
        checkpoints.append(
            {
                key: value
                for key, value in checkpoint.items()
                if key != "decisions"
            }
            | {
                "decisions": [asdict(row) for row in checkpoint["decisions"]],
            }
        )
    return {
        "selected_checkpoint": raw["selected_checkpoint"],
        "rejected_final_losers": raw["rejected_final_losers"],
        "checkpoints": checkpoints,
    }


def _detailed_reset(campaign: Campaign) -> bool:
    match = re.match(r"EXP-(\d{3})", campaign.experiment)
    if match is None or not 45 <= int(match.group(1)) <= 49:
        return False
    return bool(campaign.pairs) and all(
        pair.control.trace and pair.candidate.trace for pair in campaign.pairs
    )


def _cost_table() -> list[dict[str, object]]:
    full_hours = 10 * 2 * 600 / 3600
    full_usd = full_hours * 1.59
    return [
        {
            "fraction": fraction,
            "full_usd": round(full_usd, 6),
            "screen_usd": round(full_usd * fraction, 6),
            "saved_if_rejected_usd": round(full_usd * (1.0 - fraction), 6),
            "startup_overhead": "excluded",
        }
        for fraction in COARSE_FRACTIONS
    ]


def build_report(root: Path) -> dict[str, object]:
    campaigns, exclusions = discover_campaigns(root)
    campaigns.sort(key=lambda row: (row.experiment, _relative(row.gate_path, root)))
    exclusions.sort(key=lambda row: (_relative(row.path, root), row.reason))
    coarse = _selection(select_checkpoint(campaigns, COARSE_FRACTIONS))
    detailed = [campaign for campaign in campaigns if _detailed_reset(campaign)]
    fine = None
    if coarse["selected_checkpoint"] is not None and detailed:
        fine = _selection(select_checkpoint(detailed, FINE_FRACTIONS, fine=True))
    candidates = []
    if coarse["selected_checkpoint"] is not None:
        candidates.append((float(coarse["selected_checkpoint"]), "coarse"))
    if fine is not None and fine["selected_checkpoint"] is not None:
        candidates.append((float(fine["selected_checkpoint"]), "fine"))
    selected = min(candidates) if candidates else None
    selected_checkpoint = (
        {"mode": selected[1], "fraction": selected[0]} if selected is not None else None
    )
    sealed_evaluations = []
    for mode, selection in (("coarse", coarse), ("fine", fine)):
        if selection is None:
            continue
        for checkpoint in selection["checkpoints"]:
            for decision in checkpoint["decisions"]:
                if decision["experiment"].startswith("EXP-047"):
                    sealed_evaluations.append(
                        {
                            "mode": mode,
                            "fraction": checkpoint["fraction"],
                            "decision": decision["decision"],
                            "final_passed": decision["final_passed"],
                        }
                    )
    selected_validation = None
    if selected is not None:
        selection = fine if selected[1] == "fine" else coarse
        selected_validation = next(
            row for row in selection["checkpoints"] if row["fraction"] == selected[0]
        )
    sealed_transfer = None
    if selected_validation is not None:
        sealed_transfer = next(
            (
                row
                for row in selected_validation["decisions"]
                if row["experiment"].startswith("EXP-047")
            ),
            None,
        )
    winner_count = selected_validation["final_winners"] if selected_validation else 0
    return {
        "schema_version": 1,
        "outcome": "qualified" if selected is not None else "negative",
        "recommendation": (
            "use-rejection-only-screen" if selected is not None else "retain-full-gates"
        ),
        "selected_checkpoint": selected_checkpoint,
        "selected_validation": selected_validation,
        "sealed_transfer": sealed_transfer,
        "sealed_evaluations": sealed_evaluations,
        "estimated_saved_usd_if_rejected": (
            round(5.3 * (1.0 - selected[0]), 6) if selected is not None else None
        ),
        "zero_false_rejection_upper_95": zero_failure_upper_95(winner_count),
        "campaign_count": len(campaigns),
        "pair_count": sum(len(campaign.pairs) for campaign in campaigns),
        "sources": [_source(campaign, root) for campaign in campaigns],
        "exclusions": [_exclusion(row, root) for row in exclusions],
        "coarse": coarse,
        "fine": fine,
        "cost_table": _cost_table(),
        "limitations": [
            "short-run decisions are rejection-only and never promotion evidence",
            "campaign budgets and optimizer scopes are heterogeneous",
            "zero observed false rejections does not prove zero future risk",
        ],
    }


def render_markdown(report: dict[str, object]) -> str:
    selected = report["selected_checkpoint"]
    upper = report["zero_false_rejection_upper_95"]
    upper_text = f"{upper:.1%}" if upper is not None else "unavailable"
    if selected is None:
        conclusion = "negative: no checkpoint qualifies; retain full gates."
    else:
        validation = report["selected_validation"]
        saved = 5.3 * (1.0 - selected["fraction"])
        conclusion = (
            f"qualified: {selected['mode']} checkpoint at {selected['fraction']:.0%}; "
            f"rejected {validation['rejected_final_losers']} of "
            f"{validation['final_losers']} historical losers, continued "
            f"{validation['continued_final_winners']} of {validation['final_winners']} winners, "
            f"and would save about ${saved:.3f} per rejected ten-pair 600-second gate. "
            "Use only as a rejection-only screen."
        )
    if report["sealed_transfer"] is not None:
        sealed_text = (
            f"Sealed EXP-047 decision: {report['sealed_transfer']['decision']}; "
            f"zero-failure 95% upper bound: {upper_text}."
        )
    elif report["sealed_evaluations"]:
        decisions = {row["decision"] for row in report["sealed_evaluations"]}
        sealed_text = (
            f"Sealed EXP-047 was evaluated at {len(report['sealed_evaluations'])} checkpoints; "
            f"decisions: {', '.join(sorted(decisions))}."
        )
    else:
        sealed_text = "No sealed EXP-047 decision was available."
    lines = [
        "# Early Futility Replay",
        "",
        f"**Outcome:** {conclusion}",
        "",
        "Short-run evidence is never promotion evidence; complete frozen gates remain mandatory.",
        "",
        f"Campaigns: {report['campaign_count']}; paired topologies: {report['pair_count']}; "
        f"explicit exclusions: {len(report['exclusions'])}.",
        "",
        sealed_text,
        "",
        "The replay uses experiment-grouped optimistic catch-up bounds. Missing or invalid prefixes "
        "continue automatically. Budgets and optimizer scopes are heterogeneous, and zero observed "
        "false rejection does not prove zero future risk.",
        "",
        "## Cost reference",
        "",
        "| Screen | Full gate | Screen cost | Saved if rejected |",
        "|---:|---:|---:|---:|",
    ]
    for row in report["cost_table"]:
        lines.append(
            f"| {row['fraction']:.0%} | ${row['full_usd']:.3f} | "
            f"${row['screen_usd']:.3f} | ${row['saved_if_rejected_usd']:.3f} |"
        )
    lines.extend(["", "Costs exclude startup overhead.", ""])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = build_report(args.root)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "early_futility_report.json").write_text(
        json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    (args.output_dir / "early_futility_report.md").write_text(
        render_markdown(report), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
