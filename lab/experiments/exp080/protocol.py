"""Frozen task matrix for EXP-080."""

from __future__ import annotations


EXPERIMENT = "EXP-080-state-retention-interaction"
TOPOLOGY_SEEDS = (174, 176)
OPTIMIZER_SEED = 65101
ACTIONS = ("archive", "rescue")
STATE_MODES = ("reset", "retained")
BUDGET_SECONDS = 240
LEARNING_RATE = 0.2
ARTIFACT_SHA256 = "c70390314829ec52095b29225038f9e3e193575d3325582b6e8f38ebb29679dc"

FORK_MANIFEST_SHA256 = {
    174: "55f56fa65ab7711c9b180a4073e3bfb3d008255c894607ba122bf2383de7da81",
    176: "3de76f6bf8fc42dd8f8f2204eb1adaf83f53db124362b63cb3a4055d8bd54488",
}
HISTORICAL_TAIL_SHA256 = {
    (174, "archive"): "c6cfe637d9814de89917d7bc7e0ba2467e8361a498ee35f3d1d2759b4041a346",
    (174, "rescue"): "2dfd5a9d62361d61808d168f01c715c86c8645644ed9733ed85271ef95060b3d",
    (176, "archive"): "a34cbaf94db8c188c648dbae92ed0c92bbae628dab13e94f27c92364aa759a2e",
    (176, "rescue"): "5469ed9e25af3d7462615b2b5a93a0c870b866ef71d72abf0c378db35e59b976",
}


def task_matrix() -> tuple[tuple[int, str, str], ...]:
    return tuple(
        (topology, action, state_mode)
        for topology in TOPOLOGY_SEEDS
        for state_mode in STATE_MODES
        for action in ACTIONS
    )


def task_id(topology: int, action: str, state_mode: str) -> str:
    if (topology, action, state_mode) not in task_matrix():
        raise ValueError("task is outside the frozen EXP-080 matrix")
    return f"topology{topology}-optimizer{OPTIMIZER_SEED}-{action}-{state_mode}-240s"
