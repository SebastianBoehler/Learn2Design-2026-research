"""Frozen scientific matrix and promotion/stop gates for EXP-075."""

from __future__ import annotations

EXPERIMENT = "EXP-075-replicated-parallel8"
SCIENTIFIC_SOURCE = "301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70"
EXPECTED_EVALUATOR_FINGERPRINT = "96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68"
EXPECTED_EVALUATOR_PACKAGES = {
    "dfbench": {
        "version": "0.3.3",
        "normalized_record_sha256": "232e265d2f54c23e04994f29b240c2b8482ce1dd3021e79591cf00e21dd201a2",
        "metadata_sha256": "17f4a96496cdb00be0509024b01cfa7f594d41146eac327610ac055bde32cb0f",
    },
    "differometor": {
        "version": "0.0.5",
        "normalized_record_sha256": "e3ce9842b13a74772e6d79b2fea690eb0e36d2d8f31162a9ba789de1f99d13bc",
        "metadata_sha256": "f15c7a89818741f7c09c0c21c07546003cc337b4e5a0f008bba1cee3a1aa4126",
    },
}
EXPECTED_EVALUATOR_SOURCES = {
    "dfbench": "e23605e0339c556ad836bc9c286e4619c236cf0dceb5a3f6d003a4851f4ea258",
    "differometor": "ce6b54f02575d4e2d377f71cae02ff300c7754ce0fce753168c5bdafed5d4ec3",
}
CONTROL = "submission48-archive20-archive60"
PARALLEL = "parallel8-archive20-archive60"
ARMS = (CONTROL, PARALLEL)

TOPOLOGY_SEEDS = (320, 321, 322)
OPTIMIZER_SEEDS = (75_101, 75_102)
BUDGET_SECONDS = 600
PRIMARY_REPLICATE = 0
EXACT_REPEAT = (320, 75_101, 1)

RESET_THRESHOLDS = (0.20, 0.60)
CHECKPOINT_FRACTIONS = (0.10, 0.20, 0.25, 0.50, 0.60, 0.75, 1.00)
TRACE_EVALUATIONS = (1, 8, 32, 256, 512, 1_024)

MIN_PRIMARY_WINS = 4
MIN_TOPOLOGY_MEAN_WINS = 2
MAX_MEDIAN_DELTA = -0.20
MAX_WORST_HARM = 0.75
MIN_THROUGHPUT_RATIO = 1.80
MAX_REPEAT_ARM_SPREAD = 0.75
MAX_REPEAT_DELTA_SPREAD = 0.75


def pair_order(topology_seed: int, optimizer_seed: int, replicate: int = 0) -> tuple[str, str]:
    if topology_seed not in TOPOLOGY_SEEDS or optimizer_seed not in OPTIMIZER_SEEDS:
        raise ValueError("pair is outside EXP-075")
    if replicate not in (PRIMARY_REPLICATE, EXACT_REPEAT[2]):
        raise ValueError("replicate is outside EXP-075")
    if replicate == EXACT_REPEAT[2] and (topology_seed, optimizer_seed, replicate) != EXACT_REPEAT:
        raise ValueError("only the preregistered pair may be exactly repeated")
    index = TOPOLOGY_SEEDS.index(topology_seed) * len(OPTIMIZER_SEEDS)
    index += OPTIMIZER_SEEDS.index(optimizer_seed)
    primary = ARMS if index % 2 == 0 else tuple(reversed(ARMS))
    return tuple(reversed(primary)) if replicate == EXACT_REPEAT[2] else primary


def ordered_tasks() -> tuple[tuple[int, int, int, str], ...]:
    tasks = []
    for topology_seed in TOPOLOGY_SEEDS:
        for optimizer_seed in OPTIMIZER_SEEDS:
            for arm in pair_order(topology_seed, optimizer_seed):
                tasks.append((topology_seed, optimizer_seed, PRIMARY_REPLICATE, arm))
    for arm in pair_order(*EXACT_REPEAT):
        tasks.append((*EXACT_REPEAT, arm))
    return tuple(tasks)


def validate_task(topology_seed: int, optimizer_seed: int, replicate: int, arm: str) -> None:
    if (topology_seed, optimizer_seed, replicate, arm) not in ordered_tasks():
        raise ValueError("task is outside the frozen EXP-075 matrix")


def task_id(topology_seed: int, optimizer_seed: int, replicate: int, arm: str) -> str:
    validate_task(topology_seed, optimizer_seed, replicate, arm)
    return f"exp075-t{topology_seed}-o{optimizer_seed}-r{replicate}-{arm}"
