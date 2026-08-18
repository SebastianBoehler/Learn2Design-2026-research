"""Post-campaign telemetry queue that cannot alter scientific rows."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path


def publish_queued(
    rows: Iterable[Path], publisher: Callable[[Path], str]
) -> list[dict[str, str]]:
    statuses: list[dict[str, str]] = []
    for path in rows:
        try:
            run_id = publisher(path)
            statuses.append({"path": str(path), "status": "published", "run_id": run_id})
        except Exception as error:  # telemetry is outside the scientific control path
            statuses.append(
                {
                    "path": str(path),
                    "status": "failed",
                    "error": f"{type(error).__name__}: {error}",
                }
            )
    return statuses
