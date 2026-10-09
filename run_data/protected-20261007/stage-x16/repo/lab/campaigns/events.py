"""Append-only JSONL operational events without scientific payload mutation."""

from __future__ import annotations

import json
import os
from pathlib import Path


def append_event(path: Path, event: dict) -> None:
    if not isinstance(event.get("event"), str) or not event["event"]:
        raise ValueError("event name is required")
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(event, sort_keys=True, allow_nan=False) + "\n").encode()
    descriptor = os.open(path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "ab") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(descriptor)


def read_events(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
