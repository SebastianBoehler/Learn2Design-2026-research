"""Frozen task matrix for EXP-079."""

from __future__ import annotations

from dataclasses import dataclass


EXPERIMENT = "EXP-079-dynamic-action-response"
TOPOLOGY_SEEDS = (173, 174, 175, 176, 177)
OPTIMIZER_SEED = 65101
BUDGET_SECONDS = 90
LEARNING_RATE = 0.2
EXP078_SOURCE = "f97a12ba1b7bbda9e5ea9ed148991593971a0018d58e8ff5cb922cded3c8b3c2"
ARTIFACT_SHA256 = "c70390314829ec52095b29225038f9e3e193575d3325582b6e8f38ebb29679dc"
EXP078_RESULT_SHA256 = {
    173: "a9b2f1549aa22bf684fa081d0750cb05d98ef7e11115203cc209c4a9dd4e6f4a",
    174: "c34b0ce056b69ff5486585bffbb6edab4152779404b25d64145432d6c7bf8a1e",
    175: "e6384d9aa563ea6a7a642f2602181b7e399f350f75ca0d12c4e444a4ca0e8a64",
    176: "28932be9b6118acb998302882f89ed751b6e0b349a585ddbbb6db4f2e18f1b7f",
    177: "5be2146e02f0eec998a7c0c5cb0cb53e98c6bac996a5e69aecebc5103374c641",
}


@dataclass(frozen=True)
class Start:
    name: str
    alpha_archive: float
    beta_rescue: float


STARTS = (
    Start("current", 0.0, 0.0),
    Start("archive", 1.0, 0.0),
    Start("rescue", 0.0, 1.0),
    Start("archive-rescue-midpoint", 0.5, 0.5),
    Start("balanced-interior", 0.25, 0.25),
)


def task_id(topology_seed: int, start_name: str) -> str:
    if topology_seed not in TOPOLOGY_SEEDS or start_name not in {start.name for start in STARTS}:
        raise ValueError("task is outside the frozen EXP-079 matrix")
    return f"topology{topology_seed}-optimizer{OPTIMIZER_SEED}-{start_name}-90s"


def task_matrix() -> tuple[tuple[int, Start], ...]:
    return tuple((seed, start) for seed in TOPOLOGY_SEEDS for start in STARTS)
