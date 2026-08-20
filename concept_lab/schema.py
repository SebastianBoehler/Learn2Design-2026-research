"""Small public schemas shared by concept-lab generators."""

from dataclasses import asdict, dataclass
from typing import Literal


EvidenceKind = Literal["schematic", "measured", "inferred"]


class EvidenceError(ValueError):
    """Raised when authoritative evidence cannot be validated exactly."""


@dataclass(frozen=True)
class EvidenceLabel:
    kind: EvidenceKind
    source: str
    qualification: str | None = None

    def as_dict(self) -> dict[str, str | None]:
        return asdict(self)


@dataclass(frozen=True)
class PairDatum:
    topology_seed: int
    control: float
    candidate: float
    delta: float

    def as_dict(self) -> dict[str, int | float]:
        return asdict(self)
