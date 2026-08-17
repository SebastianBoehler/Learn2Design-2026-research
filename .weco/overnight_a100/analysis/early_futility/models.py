"""Immutable records for the early-futility replay."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GateRule:
    required_wins: int
    mean_margin: float


@dataclass(frozen=True)
class RunCurve:
    path: Path
    sha256: str
    experiment: str
    seed: int
    arm: str
    base_hash: str | None
    budget_seconds: float
    final_loss: float
    coarse_curve: dict[float, float | None]
    trace: tuple[dict[str, object], ...]


@dataclass(frozen=True)
class PairCurve:
    experiment: str
    seed: int
    control: RunCurve
    candidate: RunCurve
    final_delta: float


@dataclass(frozen=True)
class Campaign:
    experiment: str
    gate_path: Path
    gate_sha256: str
    passed: bool
    sealed: bool
    rule: GateRule
    pairs: tuple[PairCurve, ...]


@dataclass(frozen=True)
class Exclusion:
    path: Path
    experiment: str | None
    reason: str
    detail: str
