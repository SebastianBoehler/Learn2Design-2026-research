"""Frozen scientific and task identity for EXP-071."""

EXPERIMENT = "EXP-071-four-hour-dense-reset"
SUBMISSION48_SOURCE_SHA256 = "97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8"
CONTROL = "submission48-archive20-archive60"
DENSE_RESET = "dense-archive20-40-60-80"
ARMS = (CONTROL, DENSE_RESET)
LONG_TOPOLOGY_SEED = 317
REPLICATION_TOPOLOGY_SEED = 318
ALL_TOPOLOGY_SEEDS = (LONG_TOPOLOGY_SEED, REPLICATION_TOPOLOGY_SEED)
OPTIMIZER_SEED = 71101
LONG_SECONDS = 4 * 60 * 60
REPLICATION_SECONDS = 60 * 60
CONTROL_RESETS = (0.20, 0.60)
DENSE_RESETS = (0.20, 0.40, 0.60, 0.80)
LEARNING_RATE = 0.2
CHECKPOINT_FRACTIONS = (0.10, 0.20, 0.40, 0.60, 0.80, 1.00)


def task_seconds(topology_seed: int) -> int:
    if topology_seed == LONG_TOPOLOGY_SEED:
        return LONG_SECONDS
    if topology_seed == REPLICATION_TOPOLOGY_SEED:
        return REPLICATION_SECONDS
    raise ValueError("topology seed is outside EXP-071")


def arm_order(topology_seed: int) -> tuple[str, str]:
    if topology_seed not in ALL_TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside EXP-071")
    return ARMS if topology_seed == LONG_TOPOLOGY_SEED else tuple(reversed(ARMS))
