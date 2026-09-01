"""Frozen protocol constants for the EXP-073 population-scaling screen."""

from __future__ import annotations

EXPERIMENT = "EXP-073-parallel-population-scaling"
OPTIMIZER_SEED = 73_101
TOPOLOGY_SEEDS = (140, 144)
BUDGET_SECONDS = 600
POPULATION_SIZES = (8, 16, 32)
RESET_THRESHOLDS = (0.2, 0.6)
ARMS = tuple(f"parallel{population}-archive20-archive60" for population in POPULATION_SIZES)


def arm_for_population(population: int) -> str:
    if population not in POPULATION_SIZES:
        raise ValueError(f"population must be one of {POPULATION_SIZES}")
    return f"parallel{population}-archive20-archive60"


def population_for_arm(arm: str) -> int:
    if arm not in ARMS:
        raise ValueError(f"arm must be one of {ARMS}")
    return int(arm.removeprefix("parallel").split("-", maxsplit=1)[0])


def arm_order(topology_seed: int) -> tuple[str, ...]:
    if topology_seed not in TOPOLOGY_SEEDS:
        raise ValueError(f"topology seed must be one of {TOPOLOGY_SEEDS}")
    return ARMS if topology_seed == TOPOLOGY_SEEDS[0] else tuple(reversed(ARMS))
