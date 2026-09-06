"""Opt-in sampled evaluated vectors and explicit branch events for future runs."""
import json
import math
import os
from pathlib import Path
import time
import numpy as np


class SnapshotWriter:
    """Host copy plus synchronous persistence is charged to the caller's clock."""

    def __init__(self, path, *, source, base_hash):
        if any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (source, base_hash)):
            raise ValueError('full source and base SHA-256 identities required')
        self.file = Path(path).open('x', encoding='utf8')
        self.last_sample = -math.inf
        self.previous = -math.inf
        self.overhead_seconds = 0.
        self._write(dict(kind='identity', schema_version=1, source=source, base_hash=base_hash,
                         coordinates='unbounded z', interval_seconds=60))

    def _write(self, row):
        started = time.perf_counter()
        self.file.write(json.dumps(row, allow_nan=False, separators=(',', ':'))+'\n')
        self.file.flush()
        os.fsync(self.file.fileno())
        self.overhead_seconds += time.perf_counter() - started

    def _clock(self, seconds):
        if not math.isfinite(seconds) or seconds < self.previous or seconds < 0:
            raise ValueError('nonmonotonic telemetry clock')
        self.previous = seconds

    def sample(self, *, seconds, evaluation_id, branch_ids, vectors, losses, feasible):
        self._clock(seconds)
        if seconds - self.last_sample < 60:
            return False
        started = time.perf_counter()
        z = np.asarray(vectors, dtype=np.float64)
        loss = np.asarray(losses).reshape(-1)
        flags = np.asarray(feasible).reshape(-1)
        n = len(branch_ids)
        if (z.ndim != 2 or z.shape[0] != n or len(loss) != n or len(flags) != n
                or len(set(branch_ids)) != n or not np.isfinite(z).all()):
            raise ValueError('invalid evaluated snapshot shape or identity')
        row = dict(kind='evaluated', seconds=seconds, evaluation_id=evaluation_id,
                   branch_ids=list(branch_ids), vectors=z.tolist(),
                   losses=[float(v) if np.isfinite(v) else None for v in loss],
                   feasible=[bool(v) for v in flags])
        self.overhead_seconds += time.perf_counter() - started
        self._write(row)
        self.last_sample = seconds
        return True

    def event(self, *, seconds, kind, branch_id, parent_id, archive_evaluation_id):
        self._clock(seconds)
        if kind not in ('branch', 'reset', 'replacement'):
            raise ValueError('unknown branch event')
        self._write(dict(kind=kind, seconds=seconds, branch_id=branch_id, parent_id=parent_id,
                         archive_evaluation_id=archive_evaluation_id))

    def close(self):
        self.file.close()
