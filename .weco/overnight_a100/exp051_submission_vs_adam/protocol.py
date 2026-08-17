"""Frozen task matrix for EXP-051."""

CONTROL = "plain-strict-clock-adam-0.2"
CANDIDATE = "submission-archive20-archive60-adam-0.2"
ARMS = (CONTROL, CANDIDATE)
TOPOLOGY_SEEDS = tuple(range(137, 147))
OPTIMIZER_SEED = 51101
SECONDS = 1200
LEARNING_RATE = 0.2
CHECKPOINT_FRACTIONS = (0.10, 0.25, 0.50, 0.75, 1.00)
BOOTSTRAP_CONFIDENCE = 0.95
BOOTSTRAP_SAMPLES = 200_000
BOOTSTRAP_SEED = 51051

ARM_ORDER = {
    seed: (CONTROL, CANDIDATE) if index % 2 == 0 else (CANDIDATE, CONTROL)
    for index, seed in enumerate(TOPOLOGY_SEEDS)
}
