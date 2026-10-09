"""Best-effort cleanup that never skips a preregistered exact resource."""

from __future__ import annotations

from collections.abc import Callable, Iterable


class CleanupError(RuntimeError):
    def __init__(self, failures: dict[str, str]) -> None:
        self.failures = failures
        super().__init__(f"cleanup failed for: {', '.join(failures)}")


def stop_all_exact(resource_ids: Iterable[str], stop: Callable[[str], None]) -> None:
    identifiers = tuple(resource_ids)
    if not identifiers or len(set(identifiers)) != len(identifiers):
        raise ValueError("resource_ids must be non-empty and unique")
    failures: dict[str, str] = {}
    for resource_id in identifiers:
        try:
            stop(resource_id)
        except Exception as error:  # attempt every exact resource before reporting
            failures[resource_id] = f"{type(error).__name__}: {error}"
    if failures:
        raise CleanupError(failures)
