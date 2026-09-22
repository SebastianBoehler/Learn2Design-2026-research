"""Synchronous normalized-coordinate spectral projection; finite-budget heuristic."""
import numpy as np
from . import state as ps


def run(evaluator, starts, candidates, merits, rng):
    del rng  # Registered deterministic policy; no unrecorded perturbations.
    starts, candidates = np.asarray(starts, float), np.asarray(candidates, float)
    merits = np.asarray(merits, float)
    local_started_seconds = float(evaluator.elapsed)
    current = ps.state(starts, local_started_seconds)
    event_times = np.asarray(ps.EVENTS) + local_started_seconds
    used = ps.initial_usage(starts, candidates, merits)
    gradients = waves = event_index = restarts = 0
    evaluator.record('projected_start', epsilon=ps.EPS, cap=ps.CAP, history=ps.HISTORY,
        event_offsets=list(ps.EVENTS), local_started_seconds=local_started_seconds, initial=evaluator.retain('projected-initial', ps.snapshot(current=current)))
    try:
        while not evaluator.exhausted:
            result = evaluator.evaluate(current['x'].copy(), gradients=True)
            gradients += 1
            seconds = float(evaluator.elapsed)
            evaluator.record('projected_gradient', wave=gradients, update_seconds=seconds)
            ps.observe(current, result)
            trial, u, g, displacement = ps.propose(current, result)
            evaluator.record('projected_proposal', wave=gradients,
                logit_gradient_linf=np.max(np.abs(result.grad), axis=1).tolist(),
                normalized_gradient_linf=np.max(np.abs(g), axis=1).tolist(),
                displacement_linf=np.max(np.abs(displacement), axis=1).tolist(),
                min_mapping_jacobian=float(np.min(u*(1.-u))),
                outside_interior_coordinates=int(np.count_nonzero((u < ps.EPS) | (u > 1.-ps.EPS))))
            tested = evaluator.evaluate(trial, gradients=False)
            seconds = float(evaluator.elapsed)
            ps.observe(current, tested)
            accepted = ps.admit(current, trial, u, g, displacement, tested)
            waves += 1
            evaluator.record('projected_step', wave=waves, update_seconds=seconds,
                accepted=accepted.tolist(), alpha=current['alpha'].tolist())
            while event_index < len(event_times) and seconds >= event_times[event_index]:
                overdue = event_index+1 < len(event_times) and seconds >= event_times[event_index+1]
                arrays = None if overdue else ps.restart(current, candidates, merits, used, seconds)
                if arrays is None:
                    evaluator.record('projected_restart_skipped', event_index=event_index,
                        scheduled_seconds=float(event_times[event_index]), update_seconds=seconds,
                        reason='later_threshold_already_due' if overdue else 'fewer_than_four_eligible')
                else:
                    restarts += 1
                    evaluator.record('projected_restart', event_index=event_index,
                        scheduled_seconds=float(event_times[event_index]), update_seconds=seconds,
                        retained=evaluator.retain(f'projected-restart-{event_index}', arrays))
                event_index += 1
    finally:
        evaluator.record('projected_finish', gradients=gradients, waves=waves, restarts=restarts, events_processed=event_index,
            retained=evaluator.retain('projected-final', dict(
                **ps.snapshot(current=current), used=used.copy())))


def validate(directory, row):
    from .replay import validate as replay
    return replay(directory, row)
