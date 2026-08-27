"""Frozen scientific constants for the prospective EXP-069S redo."""

from lab.active_trajectory.protocol import ACTIONS, CONTINUE, ActionToken, Trajectory


EXPERIMENT = "EXP-069S-action-viability-scheduled-clock"
TOPOLOGY_SEEDS = tuple(range(308, 328))
OPTIMIZER_SEED = 69101
PREFIX_SECONDS = 120
TAIL_SECONDS = 480
TOTAL_SECONDS = 600
MICRO_WINDOW_SECONDS = 30
MINIMUM_SCORED_FRACTION = 0.98
ARTIFACT_SHA256 = "c70390314829ec52095b29225038f9e3e193575d3325582b6e8f38ebb29679dc"
DATASET_SHA256 = "149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7"


def arm_order(seed: int) -> tuple[str, ...]:
    if seed not in TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside EXP-069")
    offset = (seed - TOPOLOGY_SEEDS[0]) % len(ACTIONS)
    return ACTIONS[offset:] + ACTIONS[:offset]


def trajectory_for_arm(arm: str) -> Trajectory:
    if arm not in ACTIONS:
        raise ValueError("action arm is outside EXP-069")
    return Trajectory((ActionToken(arm, 4), ActionToken(CONTINUE, 4)))


def validate_task(seed: int, optimizer_seed: int, arm: str | None = None) -> None:
    if seed not in TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside EXP-069")
    if optimizer_seed != OPTIMIZER_SEED:
        raise ValueError("optimizer seed is outside EXP-069")
    if arm is not None and arm not in ACTIONS:
        raise ValueError("action arm is outside EXP-069")
