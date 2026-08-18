"""Validated immutable experiment specifications."""

from __future__ import annotations

from dataclasses import dataclass
import re


_SHA256 = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class ExperimentSpec:
    experiment: str
    topology_seeds: tuple[int, ...]
    optimizer_seed: int
    arms: tuple[str, ...]
    prefix_seconds: int
    tail_seconds: int
    expected_source_fingerprint: str

    @classmethod
    def from_dict(cls, value: dict) -> "ExperimentSpec":
        spec = cls(
            experiment=str(value["experiment"]),
            topology_seeds=tuple(int(seed) for seed in value["topology_seeds"]),
            optimizer_seed=int(value["optimizer_seed"]),
            arms=tuple(str(arm) for arm in value["arms"]),
            prefix_seconds=int(value["prefix_seconds"]),
            tail_seconds=int(value["tail_seconds"]),
            expected_source_fingerprint=str(value["expected_source_fingerprint"]),
        )
        spec.validate()
        return spec

    def validate(self) -> None:
        if not self.experiment.startswith("EXP-"):
            raise ValueError("experiment must use an EXP- identifier")
        if not self.topology_seeds or len(set(self.topology_seeds)) != len(self.topology_seeds):
            raise ValueError("topology_seeds must be non-empty and unique")
        if not self.arms or len(set(self.arms)) != len(self.arms):
            raise ValueError("arms must be non-empty and unique")
        if self.prefix_seconds <= 0 or self.tail_seconds <= 0:
            raise ValueError("prefix_seconds and tail_seconds must be positive")
        if _SHA256.fullmatch(self.expected_source_fingerprint) is None:
            raise ValueError("expected_source_fingerprint must be lowercase SHA-256")
