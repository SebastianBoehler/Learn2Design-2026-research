"""Print the small Round 2 restart context; never access or launch cloud jobs."""

from __future__ import annotations

from datetime import datetime
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def validate_plan(plan: dict) -> float:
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
    plan = json.loads((root / "lab/round2.json").read_text())
    total = validate_plan(plan)
    usage = json.loads((root / "lab/round2_usage.json").read_text())
    entries = usage["entries"]
    ids = [row["resource_id"] for row in entries]
    hours = [row["allocated_gpu_hours_accounted"] for row in entries]
    if len(ids) != len(set(ids)) or any(type(value) not in (int, float) or not math.isfinite(value) or value < 0 for value in hours):
        raise ValueError("invalid or duplicated resource usage")
    accounted = sum(hours)
    manifest = json.loads((root / "submissions/current/manifest.json").read_text())
    catalog = json.loads((root / "research_artifact/catalog/experiments.json").read_text())
    deadline = datetime.fromisoformat(plan["deadline"])
    remaining = (deadline - now).total_seconds() / 3600
    lines = [
        f"Round 2 restart context — {now.isoformat()}",
        f"Deadline: {plan['deadline']} ({remaining:.1f} hours remaining).",
        f"Deadline observed: {plan['deadline_verified_at']}; recheck before submission.",
        f"Freeze: {plan['candidate_freeze']}; review-ready: {plan['review_ready']}.",
        f"Budget: deadline-limited, with {plan['max_concurrent_gpus_including_exp082']} sustained GPUs. Read STATUS.md for bounded temporary lanes.",
        f"Accounted GPU time: {accounted:g} GPUh; active allocations are recorded separately. Current work estimates: {total:g} GPUh, not measured consumption.",
        f"Submitted control: {manifest['codabench_submission_id']}, SHA256 {manifest['source_sha256']}.",
        "Read STATUS.md for current operations; dates below are not live scheduler observations.",
        f"Current plan: {plan['plan']}",
        "",
        "Next work by lane:",
    ]
    lines.extend(f"- {row['id']} [{row['status']}, {row['science_gpu_hours']} science GPUh]: {row['next']}"
                 for row in plan["workstreams"])
    lines.extend(["", "Recent catalog decisions (follow evidence before reusing a claim):"])
    recent = [node for node in catalog["nodes"] if node["type"] == "experiment"][-6:]
    for node in recent:
        lines.append(f"- {node['id']}: {node['status']}; {node['evidence'][-1]}")
    lines.extend([
        "",
        "Before edits: task files and relevant evidence. Before cluster actions: docs/operations/mlcloud.md.",
        "Continue one hypothesis -> frozen protocol -> exact-job run -> raw validation -> decision.",
        "Historical snapshots and deployed sources stay frozen; unrelated dirty files are not blockers.",
        "No automatic job retry, no unapproved upload, no tuning on confirmation topologies.",
    ])
    return "\n".join(lines)


def main() -> None:
    print(render_context(ROOT, datetime.now().astimezone()))


if __name__ == "__main__":
    main()
