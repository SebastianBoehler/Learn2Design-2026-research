"""Frozen EXP-055 protocol and action identities."""

EXPERIMENT = "EXP-055R-archive-continue-selector-fork"
TOPOLOGY_SEEDS = (156, 157, 158, 159, 160, 161)
OPTIMIZER_SEED = 55101
PREFIX_SECONDS = 720
TAIL_SECONDS = 480
FIRST_ARCHIVE_ACTION_SECONDS = 240
LEARNING_RATE = 0.2

ARCHIVE_RESET = "archive-reanchor-state-reset"
CONTINUE = "continue-full-state"
ARMS = (ARCHIVE_RESET, CONTINUE)
CHECKPOINT_FRACTIONS = (0.25, 0.5, 0.75, 1.0)


def validate_task(topology_seed: int, optimizer_seed: int, arm: str) -> None:
    if topology_seed not in TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside the frozen EXP-055 matrix")
    if optimizer_seed != OPTIMIZER_SEED:
        raise ValueError("optimizer seed is outside the frozen EXP-055 matrix")
    if arm not in ARMS:
        raise ValueError("arm is outside the frozen EXP-055 matrix")
