"""Exact recovery of integer counts represented as IEEE-754 fractions."""

from __future__ import annotations

from fractions import Fraction
import math
import struct


def recover_count(fraction: float, total: int) -> int:
    """Recover a count whose true division rounds to ``fraction``."""
    exact = Fraction.from_float(fraction)
    scaled_numerator = exact.numerator * total
    lower, remainder = divmod(scaled_numerator, exact.denominator)
    candidates = [lower]
    if remainder:
        candidates.append(lower + 1)
    candidates.sort(
        key=lambda count: (
            abs(count * exact.denominator - scaled_numerator),
            count % 2,
        )
    )

    for count in candidates:
        if 0 <= count <= total and _rounds_to_float(
            Fraction(count, total), fraction, exact
        ):
            return count
    raise ValueError("fraction does not represent an integer count")


def _rounds_to_float(candidate: Fraction, target: float, exact: Fraction) -> bool:
    lower = (Fraction.from_float(math.nextafter(target, -math.inf)) + exact) / 2
    upper = (exact + Fraction.from_float(math.nextafter(target, math.inf))) / 2
    if lower < candidate < upper:
        return True
    target_bits = struct.unpack(">Q", struct.pack(">d", target))[0]
    return target_bits % 2 == 0 and candidate in (lower, upper)
