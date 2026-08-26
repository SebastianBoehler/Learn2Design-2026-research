"""Frozen macro-action grammar for active trajectory expansion."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


CONTINUE = "continue"
RESET_CURRENT = "reset-current"
ARCHIVE_RESET = "archive-reset"
ROLE_PRIOR_RESCUE = "role-prior-rescue"
ACTIONS = (CONTINUE, RESET_CURRENT, ARCHIVE_RESET, ROLE_PRIOR_RESCUE)
DURATIONS = (1, 2, 4)
MAX_TOKENS = 3


@dataclass(frozen=True)
class ActionToken:
    action: str
    micro_windows: int

    @classmethod
    def from_dict(cls, value: Mapping[str, object]) -> "ActionToken":
        action = value.get("action")
        duration = value.get("micro_windows")
        if not isinstance(action, str):
            raise ValueError("action must be a string")
        if isinstance(duration, bool) or not isinstance(duration, int):
            raise ValueError("duration must be an integer")
        return cls(action=action, micro_windows=duration)

    def as_dict(self) -> dict[str, object]:
        return {"action": self.action, "micro_windows": self.micro_windows}


@dataclass(frozen=True)
class Trajectory:
    tokens: tuple[ActionToken, ...]

    @classmethod
    def from_dict(cls, value: Mapping[str, object]) -> "Trajectory":
        raw_tokens = value.get("tokens")
        if not isinstance(raw_tokens, list):
            raise ValueError("trajectory tokens must be a list")
        tokens: list[ActionToken] = []
        for token in raw_tokens:
            if not isinstance(token, Mapping):
                raise ValueError("trajectory token must be a mapping")
            tokens.append(ActionToken.from_dict(token))
        return cls(tokens=tuple(tokens))

    def as_dict(self) -> dict[str, object]:
        return {"tokens": [token.as_dict() for token in self.tokens]}


def validate_trajectory(
    value: Trajectory,
    remaining_micro_windows: int,
    *,
    rescue_available: bool = True,
) -> None:
    """Validate one generated trajectory against the frozen grammar."""
    if isinstance(remaining_micro_windows, bool) or not isinstance(
        remaining_micro_windows, int
    ):
        raise ValueError("remaining micro-windows must be an integer")
    if remaining_micro_windows < 1:
        raise ValueError("remaining micro-windows must be positive")
    if not 1 <= len(value.tokens) <= MAX_TOKENS:
        raise ValueError("trajectory must contain one to three tokens")
    total = 0
    for token in value.tokens:
        if token.action not in ACTIONS:
            raise ValueError(f"unknown action: {token.action}")
        if isinstance(token.micro_windows, bool) or token.micro_windows not in DURATIONS:
            raise ValueError(f"invalid duration: {token.micro_windows!r}")
        if token.action == ROLE_PRIOR_RESCUE and rescue_available is not True:
            raise ValueError("role-prior rescue is unavailable")
        total += token.micro_windows
    if total > remaining_micro_windows:
        raise ValueError("trajectory exceeds remaining exploration window")

