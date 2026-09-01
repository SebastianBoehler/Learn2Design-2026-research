"""Population-sized variants of the frozen EXP-072 archive Adam optimizer."""

from __future__ import annotations

from lab.experiments.exp072.optimizer import ParallelArchiveAdam
from lab.experiments.exp073 import protocol


class PopulationArchiveAdam(ParallelArchiveAdam):
    """EXP-072 parallel Adam with only the vmap population size changed."""

    def __init__(self, population_size: int) -> None:
        if population_size not in protocol.POPULATION_SIZES:
            raise ValueError(f"population must be one of {protocol.POPULATION_SIZES}")
        super().__init__(dynamic_restarts=False)
        self.population_size = population_size
        self.algorithm_str = protocol.arm_for_population(population_size)


def make_algorithm(arm: str) -> PopulationArchiveAdam:
    return PopulationArchiveAdam(protocol.population_for_arm(arm))
