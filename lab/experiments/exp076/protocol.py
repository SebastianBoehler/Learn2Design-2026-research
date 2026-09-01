"""Frozen scientific task matrix and thresholds for EXP-076."""

from __future__ import annotations

EXPERIMENT = "EXP-076-naadam-baseline"

CONTROL = "submission48"
NAADAM = "official-naadam"
RESET_NAADAM = "reset-naadam"
STAGE_A_ARMS = (CONTROL, NAADAM, RESET_NAADAM)

BUDGET_SECONDS = 270
CHECKPOINT_FRACTIONS = (0.10, 0.20, 0.25, 0.50, 0.60, 0.75, 1.0)
TRACE_EVALUATIONS = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1_024)
PRIMARY_STATES = ((328, 76_101, 0), (329, 76_102, 0))
EXACT_REPEAT = (328, 76_101, 1)
STAGE_B_STATE = PRIMARY_STATES[0]
STAGE_B_POPULATION_SIZES = (2, 4, 8)

RESET_THRESHOLDS = (0.20, 0.60)
RESET_MAX_MEAN_DELTA = -0.10
SELECTED_MAX_MEAN_DELTA = -0.20
MIN_THROUGHPUT_RATIO = 1.80

STAGE_A_ORDERS = (
    STAGE_A_ARMS,
    (RESET_NAADAM, CONTROL, NAADAM),
    (NAADAM, RESET_NAADAM, CONTROL),
)


def ordered_stage_a_tasks() -> tuple[tuple[int, int, int, str, int], ...]:
    """Return the exact nine p1 tasks in execution order."""
    states = (*PRIMARY_STATES, EXACT_REPEAT)
    return tuple(
        (topology, optimizer, replicate, arm, 1)
        for (topology, optimizer, replicate), order in zip(states, STAGE_A_ORDERS, strict=True)
        for arm in order
    )


def ordered_stage_b_tasks(selected_arm: str) -> tuple[tuple[int, int, int, str, int], ...]:
    """Return the conditional population profile for the selected NAAdam family."""
    if selected_arm not in (NAADAM, RESET_NAADAM):
        raise ValueError("Stage B requires a selected NAAdam family")
    topology, optimizer, replicate = STAGE_B_STATE
    return tuple((topology, optimizer, replicate, selected_arm, population) for population in STAGE_B_POPULATION_SIZES)


def task_id(topology: int, optimizer: int, replicate: int, arm: str, population: int) -> str:
    """Bind every scientific task coordinate into one stable identifier."""
    task = (topology, optimizer, replicate, arm, population)
    allowed = set(ordered_stage_a_tasks())
    allowed.update(ordered_stage_b_tasks(NAADAM))
    allowed.update(ordered_stage_b_tasks(RESET_NAADAM))
    if task not in allowed:
        raise ValueError("task is outside the frozen EXP-076 matrix")
    return f"exp076-t{topology}-o{optimizer}-r{replicate}-{arm}-p{population}"
