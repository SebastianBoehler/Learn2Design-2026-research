"""Print current local research context; never access or launch cloud jobs."""

from __future__ import annotations

from datetime import datetime
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def validate_plan(plan: dict) -> float:
    """Validate the historical Round 2 plan; not current scheduling authority."""
    dates = [datetime.fromisoformat(plan[key]) for key in
             ("candidate_freeze", "review_ready", "deadline")]
    if any(date.tzinfo is None for date in dates) or not dates[0] < dates[1] < dates[2]:
        raise ValueError("freeze, review, and deadline must be ordered timezone-aware dates")
    streams = plan["workstreams"]
    ids = [row["id"] for row in streams]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("workstreams must be nonempty and unique")
    hours = [row["science_gpu_hours"] for row in streams]
    hours.append(plan["overhead_and_contingency_gpu_hours"])
    if any(type(value) not in (int, float) or not math.isfinite(value) or value < 0 for value in hours):
        raise ValueError("GPU-hours must be finite nonnegative numbers")
    total = sum(hours)
    if plan["budget_basis"] != "round2-deadline":
        raise ValueError("the user-defined budget is the Round 2 deadline")
    if plan["max_concurrent_gpus_including_exp082"] != 2:
        raise ValueError("user-confirmed concurrent GPU limit is two")
    if plan["submission_mutation_authorized"] is not False:
        raise ValueError("a research plan cannot authorize submission mutation")
    return total


def render_context(root: Path, now: datetime) -> str:
    usage = json.loads((root / "lab/round2_usage.json").read_text())
    entries = usage["entries"]
    ids = [row["resource_id"] for row in entries]
    hours = [row["allocated_gpu_hours_accounted"] for row in entries]
    if len(ids) != len(set(ids)) or any(type(value) not in (int, float) or not math.isfinite(value) or value < 0 for value in hours):
        raise ValueError("invalid or duplicated resource usage")
    accounted = sum(hours)
    manifest = json.loads((root / "submissions/current/manifest.json").read_text())
    status = (root / "STATUS.md").read_text().strip()
    lines = [
        f"Learn2Design current local context — {now.isoformat()}",
        "This command does not inspect the cluster; observation dates remain historical.",
        f"Submitted artifact: {manifest['codabench_submission_id']}, SHA256 {manifest['source_sha256']}.",
        f"Retained usage ledger: {accounted:g} allocated GPUh; incomplete/unaccounted work is separate. This is not a spending cap.",
        "Read docs/agents/research-approach.md and research_artifact/catalog/README.md.",
        "Short screens do not establish four-hour performance or reject a family.",
        "Dated plans and frozen campaign decisions are evidence, not current launch authority.",
        "",
        status,
    ]
    return "\n".join(lines)


def main() -> None:
    print(render_context(ROOT, datetime.now().astimezone()))


if __name__ == "__main__":
    main()
