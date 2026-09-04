"""Frozen scientific protocol for EXP-082."""

from __future__ import annotations

EXPERIMENT = "EXP-082-guarded-curvature-relay"
CONTROL = "archive-adam-control"
RELAY = "guarded-bfgs-relay"
ARMS = (CONTROL, RELAY)

SCREEN_TOPOLOGIES = (323, 324, 325, 326)
SCREEN_OPTIMIZER_SEEDS = (82101, 82102)
EXACT_REPEAT = (323, 82101, 1)
PREFIX_SECONDS = 1_200
TAIL_SECONDS = 2_400
RELAY_SECONDS = 360

FULL_TOPOLOGIES = (327, 328, 329)
FULL_OPTIMIZER_SEED = 82103
FULL_SECONDS = 14_400
FULL_RELAY_START_FRACTION = 0.70
FULL_RELAY_SECONDS = 1_440

CONTROL_SOURCE_SHA256 = "97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8"
EXPECTED_EVALUATOR = "96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68"
EXPECTED_DEVICE_KIND = "NVIDIA A100-PCIE-40GB"


def stage_a_matrix() -> tuple[tuple[int, int, int], ...]:
    seed = SCREEN_OPTIMIZER_SEEDS[0]
    return tuple((topology, seed, 0) for topology in SCREEN_TOPOLOGIES)


def stage_b_matrix() -> tuple[tuple[int, int, int], ...]:
    seed = SCREEN_OPTIMIZER_SEEDS[1]
    second_seed = tuple((topology, seed, 0) for topology in SCREEN_TOPOLOGIES)
    return second_seed + (EXACT_REPEAT,)


def short_matrix() -> tuple[tuple[int, int, int], ...]:
    return stage_a_matrix() + stage_b_matrix()


def full_matrix() -> tuple[tuple[int, int], ...]:
    return tuple((topology, FULL_OPTIMIZER_SEED) for topology in FULL_TOPOLOGIES)


def pair_id(topology: int, optimizer_seed: int, replicate: int) -> str:
    task = (topology, optimizer_seed, replicate)
    if task not in short_matrix():
        raise ValueError("task is outside the frozen EXP-082 short matrix")
    return f"exp082-short-t{topology}-o{optimizer_seed}-r{replicate}"


def full_id(topology: int, optimizer_seed: int) -> str:
    if (topology, optimizer_seed) not in full_matrix():
        raise ValueError("task is outside the frozen EXP-082 full matrix")
    return f"exp082-full-t{topology}-o{optimizer_seed}"


def arm_order(topology: int, optimizer_seed: int, replicate: int = 0) -> tuple[str, str]:
    _ = replicate
    return ARMS if (topology + optimizer_seed) % 2 == 0 else tuple(reversed(ARMS))
