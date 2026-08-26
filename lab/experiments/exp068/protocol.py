"""Frozen EXP-068/069 identities used by the compatibility probe."""

EXPERIMENT = "EXP-068-active-trajectory-preflight"
TOPOLOGY_SEEDS = tuple(range(178, 198))
OPTIMIZER_SEED = 69101
MODEL_SEED = 68001
PREFIX_SECONDS = 120
TAIL_SECONDS = 480
TOTAL_SECONDS = PREFIX_SECONDS + TAIL_SECONDS
SCHEDULE = {"prefix": 0.2, "explore": 0.4, "refine": 0.4}

