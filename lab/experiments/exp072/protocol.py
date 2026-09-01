"""Frozen scientific and task identity for EXP-072."""

EXPERIMENT = "EXP-072-parallel-adam-short-horizon"
SUBMISSION48_SOURCE_SHA256 = "97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8"
CONTROL = "submission48-archive20-archive60"
PARALLEL = "parallel8-archive20-archive60"
PARALLEL_RESTART = "parallel8-stagnation-restart"
ARMS = (CONTROL, PARALLEL, PARALLEL_RESTART)
CANDIDATES = (PARALLEL, PARALLEL_RESTART)

DIAGNOSTIC_TOPOLOGY_SEEDS = (140, 144)
FRESH_TOPOLOGY_SEEDS = (319, 320, 321, 322)
REPLICATION_TOPOLOGY_SEEDS = (323,)
ALL_TOPOLOGY_SEEDS = DIAGNOSTIC_TOPOLOGY_SEEDS + FRESH_TOPOLOGY_SEEDS + REPLICATION_TOPOLOGY_SEEDS

OPTIMIZER_SEED = 72101
DIAGNOSTIC_SECONDS = 600
FRESH_SECONDS = 1200
REPLICATION_SECONDS = 3600
LEARNING_RATE = 0.2
POPULATION_SIZE = 8
RESET_THRESHOLDS = (0.20, 0.60)
STALL_FRACTION = 0.08
CHECKPOINT_FRACTIONS = (0.10, 0.25, 0.50, 0.75, 1.00)

MIN_THROUGHPUT_RATIO = 1.8
STAGE_A_MAX_HARM = 1.0
STAGE_B_MEAN_DELTA = -0.20
STAGE_B_MAX_HARM = 0.75


def stage_for_seed(topology_seed: int) -> str:
    if topology_seed in DIAGNOSTIC_TOPOLOGY_SEEDS:
        return "A"
    if topology_seed in FRESH_TOPOLOGY_SEEDS:
        return "B"
    if topology_seed in REPLICATION_TOPOLOGY_SEEDS:
        return "C"
    raise ValueError("topology seed is outside EXP-072")


def task_seconds(topology_seed: int) -> int:
    stage = stage_for_seed(topology_seed)
    return {"A": DIAGNOSTIC_SECONDS, "B": FRESH_SECONDS, "C": REPLICATION_SECONDS}[stage]


def stage_a_order(topology_seed: int) -> tuple[str, ...]:
    if topology_seed not in DIAGNOSTIC_TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside EXP-072 stage A")
    return ARMS if DIAGNOSTIC_TOPOLOGY_SEEDS.index(topology_seed) % 2 == 0 else tuple(reversed(ARMS))


def pair_order(topology_seed: int, candidate: str) -> tuple[str, str]:
    if topology_seed not in FRESH_TOPOLOGY_SEEDS + REPLICATION_TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside EXP-072 paired stages")
    if candidate not in CANDIDATES:
        raise ValueError("candidate is outside EXP-072")
    pair = (CONTROL, candidate)
    index = (FRESH_TOPOLOGY_SEEDS + REPLICATION_TOPOLOGY_SEEDS).index(topology_seed)
    return pair if index % 2 == 0 else tuple(reversed(pair))
