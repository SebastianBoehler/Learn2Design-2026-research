"""Frozen scientific and task identity for EXP-070."""

EXPERIMENT = "EXP-070-restart-cma-basin-screen"
CONTROL = "submission48-archive20-archive60"
BIPOP_ADAM = "bipop25-feasible-elite-adam75"
ARMS = (CONTROL, BIPOP_ADAM)
INITIAL_TOPOLOGY_SEEDS = (309, 310, 311, 312)
EXTENSION_TOPOLOGY_SEEDS = (313, 314, 315, 316)
ALL_TOPOLOGY_SEEDS = INITIAL_TOPOLOGY_SEEDS + EXTENSION_TOPOLOGY_SEEDS
OPTIMIZER_SEED = 70101
BUDGET_SECONDS = 1200
LEARNING_RATE = 0.2
BIPOP_FRACTION = 0.25
BIPOP_BATCH_SIZE = 20
BIPOP_POP_SIZE = 20
BIPOP_MAX_RESTARTS = 10
BIPOP_ITERATIONS_PER_RESTART = 24
CHECKPOINT_FRACTIONS = (0.10, 0.25, 0.50, 0.75, 1.00)


def arm_order(topology_seed: int) -> tuple[str, str]:
    if topology_seed not in ALL_TOPOLOGY_SEEDS:
        raise ValueError("topology seed is outside EXP-070")
    index = ALL_TOPOLOGY_SEEDS.index(topology_seed)
    return ARMS if index % 2 == 0 else tuple(reversed(ARMS))
