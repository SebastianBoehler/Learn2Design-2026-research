"""Load frozen EXP-046 mechanism dependencies without copying them."""

from __future__ import annotations

from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXP046 = HERE.parent / "exp046_archive_reanchor"


def add_exp046_dependencies() -> None:
    value = str(EXP046)
    if value not in sys.path:
        sys.path.append(value)
