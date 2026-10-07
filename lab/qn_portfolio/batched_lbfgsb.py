"""Run K scipy L-BFGS-B instances concurrently and evaluate their requests in one batch.

Each instance runs in its own thread; its objective call deposits a point and
blocks.  The coordinator evaluates all pending points in one batched call (the
simulator's batch-8 throughput is ~3x batch 1) and wakes the waiting threads.
Box constraints are exact, so no sigmoid saturation exists in these coordinates.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize


class _Stop(Exception):
    pass


@dataclass
class Slot:
    point: np.ndarray | None = None
    result: tuple | None = None
    ready: threading.Event = field(default_factory=threading.Event)
    alive: bool = True


class BatchedLBFGSB:
    """evaluate(U) -> (loss[B], grad[B, n], feasible[B]) on u-space points in [0, 1]^n."""

    def __init__(self, evaluate, n_params, *, maxcor=20, deadline=None, on_eval=None, bounds=None):
        self.evaluate, self.n, self.maxcor = evaluate, n_params, maxcor
        self.deadline, self.on_eval = deadline, on_eval
        self.bounds = [(0.0, 1.0)] * n_params if bounds is None else bounds
        self.lock = threading.Condition()
        self.batches = 0

    def _fun(self, slot):
        def fun(u):
            if self.deadline is not None and time.time() > self.deadline:
                raise _Stop
            with self.lock:
                slot.point, slot.result = np.array(u, float), None
                slot.ready.clear()
                self.lock.notify_all()
            slot.ready.wait()
            if slot.result is None:
                raise _Stop
            return slot.result
        return fun

    def _worker(self, slot, start, out, restarts):
        u = np.asarray(start, float)
        try:
            for _ in range(restarts + 1):
                res = minimize(self._fun(slot), u, jac=True, method='L-BFGS-B', bounds=self.bounds,
                               options=dict(maxiter=10 ** 6, maxcor=self.maxcor, ftol=1e-15, gtol=1e-12))
                out.append((float(res.fun), res.x.copy(), int(res.nit)))
                u = res.x
        except _Stop:
            pass
        finally:
            with self.lock:
                slot.alive, slot.point = False, None
                self.lock.notify_all()

    def run(self, starts, restarts=0):
        slots = [Slot() for _ in starts]
        outs = [[] for _ in starts]
        threads = [threading.Thread(target=self._worker, args=(s, x, o, restarts), daemon=True)
                   for s, x, o in zip(slots, starts, outs)]
        for t in threads:
            t.start()
        try:
            while True:
                with self.lock:  # wait until every live instance has a pending point
                    self.lock.wait_for(lambda: all((not s.alive) or s.point is not None for s in slots))
                    pending = [s for s in slots if s.alive and s.point is not None]
                    if not pending:
                        break
                    U = np.stack([s.point for s in pending])
                    for s in pending:
                        s.point = None
                loss, grad, feas = self.evaluate(U)
                self.batches += 1
                if self.on_eval is not None:
                    self.on_eval(U, loss, feas)
                for s, l, g in zip(pending, np.asarray(loss, float), np.asarray(grad, float)):
                    ok = np.isfinite(l)
                    s.result = (float(l) if ok else 1e6, np.where(np.isfinite(g), g, 0.0) if ok else np.zeros(self.n))
                    s.ready.set()
        finally:
            # A budget stop or evaluator error must unblock every scipy worker.
            self.deadline = 0.0
            for s in slots:
                s.result = None
                s.ready.set()
            for t in threads:
                t.join(timeout=5)
        return outs
