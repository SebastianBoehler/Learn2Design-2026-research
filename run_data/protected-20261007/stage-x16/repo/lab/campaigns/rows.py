"""Fail-closed validation for future persisted campaign rows."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math

from .spec import ExperimentSpec


@dataclass(frozen=True)
class RowExpectation:
    experiment: str
    stage: str
    topology_seed: int
    optimizer_seed: int
    arm: str | None
    prefix_seconds: int
    tail_seconds: int | None
    campaign_source_fingerprint: str
    base_hash: str
    fork_state_fingerprint: str

    @classmethod
    def for_tail(
        cls,
        spec: ExperimentSpec,
        *,
        topology_seed: int,
        arm: str,
        base_hash: str,
        fork_state_fingerprint: str,
    ) -> "RowExpectation":
        if topology_seed not in spec.topology_seeds:
            raise ValueError("topology_seed is outside the experiment specification")
        if arm not in spec.arms:
            raise ValueError("arm is outside the experiment specification")
        return cls(
            experiment=spec.experiment,
            stage="tail",
            topology_seed=topology_seed,
            optimizer_seed=spec.optimizer_seed,
            arm=arm,
            prefix_seconds=spec.prefix_seconds,
            tail_seconds=spec.tail_seconds,
            campaign_source_fingerprint=spec.expected_source_fingerprint,
            base_hash=base_hash,
            fork_state_fingerprint=fork_state_fingerprint,
        )

    def as_dict(self) -> dict:
        return asdict(self)


def validate_row(row: dict, expected: RowExpectation) -> None:
    for field, value in expected.as_dict().items():
        if row.get(field) != value:
            raise ValueError(
                f"row {field} mismatch: expected={value!r} actual={row.get(field)!r}"
            )
    if row.get("status") != "success":
        raise ValueError("row status must be success")
    if row.get("strict_clock_ok") is not True:
        raise ValueError("row strict_clock_ok must be true")
    loss = row.get("best_feasible_loss")
    if (
        isinstance(loss, bool)
        or not isinstance(loss, (int, float))
        or not math.isfinite(float(loss))
    ):
        raise ValueError("row best_feasible_loss must be finite")
    scored = row.get("scored_seconds")
    if (
        isinstance(scored, bool)
        or not isinstance(scored, (int, float))
        or not math.isfinite(float(scored))
        or scored <= 0
    ):
        raise ValueError("row scored_seconds must be positive and finite")
