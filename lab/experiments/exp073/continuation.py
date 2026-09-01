"""Frozen task planning for the infrastructure-only EXP-072 continuation."""

from __future__ import annotations

from lab.experiments.exp072 import protocol


def selected_candidate(stage_a_summary: dict) -> str:
    if (
        stage_a_summary.get("stage") != "A"
        or stage_a_summary.get("decision") != "run_stage_b"
        or stage_a_summary.get("selected_candidate") != protocol.PARALLEL
        or stage_a_summary.get("submission_promotion_authorized") is not False
    ):
        raise ValueError("summary differs from the frozen Stage A selection")
    return protocol.PARALLEL


def stage_b_tasks(completed: set[tuple[int, str]], candidate: str) -> list[tuple[int, str]]:
    if candidate != protocol.PARALLEL:
        raise ValueError("candidate differs from the frozen Stage A selection")
    matrix = [
        (seed, arm)
        for seed in protocol.FRESH_TOPOLOGY_SEEDS
        for arm in protocol.pair_order(seed, candidate)
    ]
    unknown = completed - set(matrix)
    if unknown:
        raise ValueError(f"completed tasks are outside EXP-072 Stage B: {sorted(unknown)}")
    return [task for task in matrix if task not in completed]


def stage_c_tasks(candidate: str) -> list[tuple[int, str]]:
    if candidate != protocol.PARALLEL:
        raise ValueError("candidate differs from the frozen Stage A selection")
    return [
        (seed, arm)
        for seed in protocol.REPLICATION_TOPOLOGY_SEEDS
        for arm in protocol.pair_order(seed, candidate)
    ]
