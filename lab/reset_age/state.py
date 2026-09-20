"""Per-slot correction lifetime and bounded, symmetric event observations."""
import time
import numpy as np


class CorrectionAge:
    def __init__(self, slots, corrected):
        self.ages = np.zeros(slots, dtype=np.int64)
        self.corrected = corrected
        self.global_step = 0
        self.events = []
        self.samples = []
        self.observation_seconds = 0.0
        self.bookkeeping_seconds = 0.0

    def advance(self, step):
        started = time.perf_counter()
        if step != self.global_step + 1:
            raise ValueError('nonsequential or resumed correction clock')
        self.global_step = step
        self.ages += 1
        result = self.ages[:, None] if self.corrected else step
        self.bookkeeping_seconds += time.perf_counter() - started
        return result

    def clear(self, kind, indices, step, progress):
        started = time.perf_counter()
        indices = np.asarray(indices, dtype=np.int64)
        if step != self.global_step or len(set(indices.tolist())) != len(indices):
            raise ValueError('invalid moment-clear event')
        if np.any(indices < 0) or np.any(indices >= len(self.ages)):
            raise ValueError('moment-clear slot out of range')
        self.events.append(dict(kind=kind, step=int(step), progress=float(progress),
                                slots=indices.tolist(), ages_before=self.ages[indices].tolist()))
        self.ages[indices] = 0
        self.bookkeeping_seconds += time.perf_counter() - started

    def observe(self, update, gradient, losses, feasible, progress, seconds):
        if not any(0 < self.global_step - e['step'] <= 100 for e in self.events):
            return
        started = time.perf_counter()
        u, g = np.asarray(update), np.asarray(gradient)
        self.samples.append(dict(step=self.global_step, ages=self.ages.tolist(),
            progress=float(progress), seconds=float(seconds),
            update_norm=np.linalg.norm(u, axis=1).tolist(),
            gradient_norm=np.linalg.norm(g, axis=1).tolist(),
            finite_update=np.isfinite(u).all(axis=1).tolist(),
            losses=[float(x) if np.isfinite(x) else None for x in losses],
            feasible=np.asarray(feasible, dtype=bool).tolist()))
        self.observation_seconds += time.perf_counter() - started

    def report(self):
        return dict(corrected=self.corrected, global_step=self.global_step,
                    ages=self.ages.tolist(), events=self.events, samples=self.samples,
                    bookkeeping_seconds=self.bookkeeping_seconds,
                    observation_seconds=self.observation_seconds)
