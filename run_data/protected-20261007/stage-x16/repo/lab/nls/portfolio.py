"""Restart portfolio: K independent N runs, each in its own slice of one scored clock.

Every segment is a fresh optimizer instance with its own seed.  The Objective's
lifecycle allows one start_logging() and pre-logging warmups/space setup only, so
SegmentObjective starts the real clock once, ignores repeated space setup (the
mapping is identical) and replays each warmup's original outcome: a batch size
that ran out of memory in segment 1 fails again instead of running unwarmed.
The real Objective scores the best feasible point over all segments.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from lab.r3_replay.diag import best_feasible, curve
from lab.r3_replay.seeds import R3_SEEDS
from lab.r3_replay.variants import load


class SegmentObjective:
    def __init__(self, real, seconds, warmups):
        object.__setattr__(self, '_real', real)
        object.__setattr__(self, '_seconds', float(seconds))
        object.__setattr__(self, '_warmups', warmups)  # shared across segments
        object.__setattr__(self, '_t0', None)

    def _logging(self):
        return self._warmups.get('__started__', False)

    def start_logging(self):
        if not self._logging():
            self._real.start_logging()
            self._warmups['__started__'] = True
        object.__setattr__(self, '_t0', float(self._real.time_elapsed))

    def set_space_mode(self, *args, **kwargs):
        if not self._logging():
            return self._real.set_space_mode(*args, **kwargs)

    def set_penalty_fn(self, *args, **kwargs):
        if not self._logging():
            return self._real.set_penalty_fn(*args, **kwargs)

    def _warmup(self, name, *args, **kwargs):
        key = (name, args, tuple(sorted(kwargs.items())))
        if not self._logging():
            try:
                out = getattr(self._real, name)(*args, **kwargs)
            except Exception as error:
                self._warmups[key] = error
                raise
            self._warmups[key] = None
            return out
        error = self._warmups.get(key)
        if error is not None:
            raise RuntimeError(f'replayed warmup failure: {error!r}')
        if key not in self._warmups:
            raise RuntimeError(f'unwarmed configuration after logging started: {key}')
        return None

    @property
    def budget_exceeded(self):
        if self._real.budget_exceeded:
            return True
        return self._t0 is not None and self._real.time_elapsed - self._t0 >= self._seconds

    @property
    def budget_progress_fraction(self):
        if self._t0 is None:
            return 0.0
        return min(1.0, (self._real.time_elapsed - self._t0) / self._seconds)

    @property
    def max_time(self):
        return self._seconds

    def __getattr__(self, name):
        if name.startswith('warmup_'):
            return lambda *a, **k: self._warmup(name, *a, **k)
        return getattr(self._real, name)

    def __setattr__(self, name, value):
        setattr(self._real, name, value)


def segment_best(obj, start, end):
    """Best feasible loss logged inside one segment's time window (not the global record)."""
    import numpy as np
    best = None
    for loss, feas, t in zip(obj.loss_history, obj.is_feasible_history, obj.time_steps):
        if loss is None or feas is None or not (start <= t <= end):
            continue
        loss, feas = np.atleast_1d(np.asarray(loss, float)), np.atleast_1d(np.asarray(feas, bool))
        ok = feas & np.isfinite(loss)
        if ok.any() and (best is None or loss[ok].min() < best):
            best = float(loss[ok].min())
    return best


def run(case, segments, seconds, assets, out, variant='N'):
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    topology_seed, optimizer_seed = R3_SEEDS[case]
    problem = UIFOProblem(size=3, topology_seed=topology_seed)
    obj = Objective(problem, max_time=seconds, verbose=0, save_batched_params_history=True,
                    save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    warmups, rows, started = {}, [], time.time()
    slice_seconds = seconds / segments
    for k in range(segments):
        if obj.budget_exceeded:
            break
        seed = optimizer_seed + 1000003 * k
        before = float(obj.time_elapsed) if warmups.get('__started__') else 0.0
        algorithm = load(assets, variant)
        algorithm.optimize(SegmentObjective(obj, slice_seconds, warmups), random_seed=seed)
        end = float(obj.time_elapsed)
        rows.append(dict(segment=k, seed=seed, start=before, end=end,
                         phase_log=list(algorithm.phase_log)[-12:],
                         segment_best=segment_best(obj, before, end)))
    loss, _, t_best = best_feasible(obj)
    pts = curve(obj)
    result = dict(case=case + 1, variant=f'{variant}-portfolio{segments}', budget_seconds=seconds,
                  topology_seed=topology_seed, optimizer_seed=optimizer_seed, segments=rows,
                  best_feasible_loss=loss, best_seconds=t_best, eval_count=int(obj.eval_count),
                  wall_seconds=time.time() - started, curve=pts,
                  at={m: min([b for t, b in pts if t <= 60 * m], default=None)
                      for m in (15, 30, 60, 90, 120, 180, 240)})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', type=int, required=True)
    parser.add_argument('--segments', type=int, required=True)
    parser.add_argument('--seconds', type=float, required=True)
    parser.add_argument('--variant', default='N')
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    r = run(args.case, args.segments, args.seconds, args.assets, args.out, args.variant)
    print(json.dumps({k: r[k] for k in ('case', 'variant', 'best_feasible_loss', 'eval_count')}))


if __name__ == '__main__':
    main()
