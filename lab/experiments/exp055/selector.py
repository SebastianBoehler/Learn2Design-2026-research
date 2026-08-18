"""Prospectively frozen one-feature selector derived only from EXP-047."""

from __future__ import annotations

from .protocol import ARCHIVE_RESET, CONTINUE


ALIGNMENT_THRESHOLD = 0.25
TRAINING_EXPERIMENT = "EXP-047"


def select_action(features: dict) -> str:
    alignment = features.get("descent_alignment")
    if alignment is None or float(alignment) < ALIGNMENT_THRESHOLD:
        return ARCHIVE_RESET
    return CONTINUE
