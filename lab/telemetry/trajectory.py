"""Durable evaluated positions and ancestry; opt-in, charged to the run clock."""
import hashlib
import json
import os
from pathlib import Path
import time

import numpy as np


class TrajectoryRecorder:
    """One append-only stream per fresh run; no interpolation or inferred parents."""

    def __init__(self, path, identity):
        for key in ('source_sha256', 'fork_sha256', 'instrumented_sha256'):
            value = identity[key]
            if len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
                raise ValueError('invalid source identity: ' + key)
        self.path, self.identity = Path(path), identity
        self.file = self.path.open('x', encoding='utf8')
        self.overhead_seconds = 0.
        self.started = False
        self.ids, self.archive, self.merits = [], [], []
        self.serial = self.frames = self.events = 0
        self.previous = 0.

    def _write(self, row):
        self.file.write(json.dumps(row, allow_nan=False, separators=(',', ':')) + '\n')
        self.file.flush()
        os.fsync(self.file.fileno())

    def _clock(self, objective):
        seconds = float(objective.time_elapsed)
        if not np.isfinite(seconds) or seconds < self.previous:
            raise ValueError('nonmonotonic trajectory clock')
        self.previous = seconds
        return seconds

    def begin(self, objective):
        start = time.perf_counter()
        if self.started:
            raise ValueError('trajectory cannot resume or restart')
        base = dict(problem_spec=objective.problem_spec,
                    bounds=np.asarray(objective.bounds).tolist(),
                    optimization_pairs=[list(p) for p in objective.optimization_pairs])
        base_hash = hashlib.sha256(json.dumps(base, sort_keys=True, default=str).encode()).hexdigest()
        self._write(dict(kind='identity', schema_version=2, **self.identity,
                         base_hash=base_hash, base=base, coordinates='unbounded z',
                         mapping='bounded = lower + (upper-lower) * sigmoid(z)',
                         coverage='Every accepted main-loop batch; screening and refinement excluded',
                         seconds=self._clock(objective)))
        self.started = True
        self.overhead_seconds += time.perf_counter() - start

    def _new_id(self):
        value = f'candidate-{self.serial}'
        self.serial += 1
        return value

    def evaluated(self, objective, before, vectors, losses, feasible, penalty):
        start = time.perf_counter()
        if not self.started:
            raise ValueError('recording before start_logging')
        n, after = len(losses), int(objective.eval_count)
        seconds = self._clock(objective)
        if after - before != n:
            self._write(dict(kind='coverage_gap', seconds=seconds, before=int(before),
                             after=after, proposed_count=n, reason='partial or refused batch'))
            self.overhead_seconds += time.perf_counter() - start
            return
        z = np.asarray(vectors, dtype=np.float64)
        loss, flags, penalties = np.asarray(losses), np.asarray(feasible), np.asarray(penalty)
        if (z.ndim != 2 or z.shape[0] != n or not np.isfinite(z).all()
                or loss.shape != (n,) or flags.shape != (n,) or penalties.shape != (n,)):
            raise ValueError('invalid evaluated population')
        if not self.ids:
            self.ids = [self._new_id() for _ in range(n)]
            self.archive, self.merits = [None] * n, np.full(n, np.inf)
        if len(self.ids) != n:
            raise ValueError('population changed without lineage event')
        frame = self.frames
        self._write(dict(kind='evaluated', frame=frame, seconds=seconds,
                         evaluation_ids=list(range(int(before) + 1, after + 1)),
                         candidate_ids=self.ids.copy(), vectors=z.tolist(),
                         losses=[float(v) if np.isfinite(v) else None for v in loss],
                         feasible=flags.astype(bool).tolist()))
        merit = np.where(flags, loss, 1e3 + penalties)
        for slot in np.flatnonzero(np.isfinite(merit) & (merit < self.merits)):
            self.merits[slot] = merit[slot]
            self.archive[slot] = dict(candidate_id=self.ids[slot], frame=frame,
                                      slot=int(slot), evaluation_id=int(before) + int(slot) + 1)
        self.frames += 1
        self.overhead_seconds += time.perf_counter() - start

    def replace(self, objective, slot, reason, parent_slot=None, donor=None):
        start = time.perf_counter()
        if not self.ids:
            raise ValueError('replacement without an accepted population')
        parent = self.archive[int(parent_slot)] if parent_slot is not None else None
        if parent_slot is not None and parent is None:
            raise ValueError('replacement references an unrecorded archive')
        previous = self.ids[int(slot)]
        self.ids[int(slot)] = self._new_id()
        self._write(dict(kind='replacement', seconds=self._clock(objective), slot=int(slot),
                         previous_id=previous, candidate_id=self.ids[int(slot)],
                         reason=reason, parent=parent, donor=donor))
        self.events += 1
        self.overhead_seconds += time.perf_counter() - start

    def reset(self, objective, slots, reason, *, clear_archive=False):
        start = time.perf_counter()
        slots = [int(i) for i in slots]
        self._write(dict(kind='reset', seconds=self._clock(objective), slots=slots,
                         candidate_ids=[self.ids[i] for i in slots], reason=reason,
                         state=['adam_m', 'adam_v'], archive_cleared=clear_archive))
        if clear_archive:
            for i in slots:
                self.archive[i], self.merits[i] = None, np.inf
        self.events += 1
        self.overhead_seconds += time.perf_counter() - start

    def close(self, objective, status):
        try:
            self._write(dict(kind='terminal', status=status, seconds=self._clock(objective),
                             frames=self.frames, events=self.events,
                             recorder_seconds=self.overhead_seconds,
                             overhead_scope='host conversion, serialization and durable writes; excludes terminal write'))
        finally:
            self.file.close()
