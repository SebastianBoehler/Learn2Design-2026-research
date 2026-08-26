"""Small exact-type and numeric validators shared by EXP-067 audits."""

from __future__ import annotations

import math

from .errors import EvidenceError
from .integer_counts import recover_count


def finite(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise EvidenceError(f"{field} must be finite")
    try:
        number = float(value)
    except (OverflowError, TypeError, ValueError) as error:
        raise EvidenceError(f"{field} must be finite") from error
    if not math.isfinite(number):
        raise EvidenceError(f"{field} must be finite")
    return number


def bounded(value: object, field: str, lower: float, upper: float) -> float:
    number = finite(value, field)
    if not lower <= number <= upper:
        raise EvidenceError(f"{field} must be in [{lower:g}, {upper:g}]")
    return number


def is_exact_int(value: object, expected: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value == expected


def require_count(value: object, field: str, *, maximum: int) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value < 0
        or value > maximum
    ):
        raise EvidenceError(f"{field} must be an integer in [0, {maximum}]")
    return value


def require_count_fraction(
    count_value: object, fraction_value: object, total: int, field: str
) -> float:
    count = require_count(count_value, f"{field}_count", maximum=total)
    fraction = bounded(fraction_value, f"{field}_fraction", 0.0, 1.0)
    try:
        recovered = recover_count(fraction, total)
    except (ArithmeticError, TypeError, ValueError) as error:
        raise EvidenceError(f"{field}_fraction does not encode an integer count") from error
    if recovered != count:
        raise EvidenceError(f"{field}_fraction does not match {field}_count")
    return fraction


def is_sha256(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(char in "0123456789abcdef" for char in value)
    )
