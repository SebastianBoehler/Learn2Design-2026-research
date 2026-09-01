"""Frozen scientific matrix and gates for EXP-074."""

from __future__ import annotations

EXPERIMENT = "EXP-074R-detached-parallel-recovery"
EXP072_SOURCE = "301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70"
EXP073_SOURCE = "037d6481efd9368169157dea23aebd85bf54a369c6b218dad53880d2661b5e42"

CONTROL = "submission48-archive20-archive60"
PARALLEL8 = "parallel8-archive20-archive60"
RECOVERY_STAGE = "topology319_recovery"
RECOVERY_TOPOLOGY_SEED = 319
RECOVERY_OPTIMIZER_SEED = 72_101
RECOVERY_SECONDS = 1_200

SCALING_STAGE = "diagnostic_population_scaling"
SCALING_TOPOLOGY_SEEDS = (140, 144)
SCALING_OPTIMIZER_SEED = 73_101
SCALING_SECONDS = 600
POPULATION_SIZES = (8, 16, 32)
SCALING_ARMS = tuple(f"parallel{size}-archive20-archive60" for size in POPULATION_SIZES)

RESET_THRESHOLDS = (0.2, 0.6)
MIN_THROUGHPUT_RATIO = 1.8
DIRECT_PASS_DELTA = -0.20
DIRECT_STOP_HARM = 0.75
SCALING_MAX_HARM = 0.75


def arm_for_population(population: int) -> str:
    if population not in POPULATION_SIZES:
        raise ValueError(f"population must be one of {POPULATION_SIZES}")
    return f"parallel{population}-archive20-archive60"


def population_for_arm(arm: str) -> int:
    if arm not in SCALING_ARMS:
        raise ValueError(f"arm must be one of {SCALING_ARMS}")
    return int(arm.removeprefix("parallel").split("-", maxsplit=1)[0])


def scaling_order(topology_seed: int) -> tuple[str, ...]:
    if topology_seed not in SCALING_TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside diagnostic scaling")
    return SCALING_ARMS if topology_seed == SCALING_TOPOLOGY_SEEDS[0] else tuple(reversed(SCALING_ARMS))


def scientific_source_for_stage(stage: str) -> str:
    if stage == RECOVERY_STAGE:
        return EXP072_SOURCE
    if stage == SCALING_STAGE:
        return EXP073_SOURCE
    raise ValueError("stage is outside EXP-074")
