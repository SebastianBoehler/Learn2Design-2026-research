"""Future-only no-clobber persistence for immutable campaign artifacts."""

from __future__ import annotations

import json
import os
from pathlib import Path
import time


def write_json_durable_no_clobber(path: Path, payload: dict) -> None:
    """Atomically create one durable JSON object without replacing prior evidence."""
    encoded = (json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    write_bytes_durable_no_clobber(path, encoded)


def write_bytes_durable_no_clobber(path: Path, payload: bytes) -> None:
    """Atomically create one durable byte artifact without replacing prior evidence."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.{time.time_ns()}.tmp")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        os.close(descriptor)
        temporary.unlink(missing_ok=True)
