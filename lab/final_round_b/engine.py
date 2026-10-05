"""Charged Objective execution, full-state retention and explicit lane failures."""
import math
import time

import jax.numpy as jnp
import numpy as np

from lab.public_reference.phases import mechanism_failures
from lab.experiment_context import public_context
from .checkpoint import write_checkpoint, write_screen
from .schedule import Schedule
from .state import State


def rates(algorithm, progress):
    if not math.isfinite(progress) or not 0 <= progress <= 1:
        raise ValueError('B global progress is invalid')
    onset = algorithm.decay_onset
    q = 1. if onset >= 1. else min(1., max(0., (progress-onset)/(1-onset)))
    lr = algorithm.lr * (algorithm.lr_final_frac + (1-algorithm.lr_final_frac)*(1-q))
    sigma = algorithm.noise_final + (algorithm.noise0-algorithm.noise_final)*max(
        0., 1-progress/algorithm.noise_decay_prog)
    return lr, sigma


def persist(algorithm, objective, seed, status, event=None):
    if algorithm.b_directory is None:
        return
    started = time.perf_counter()
    state, schedule = algorithm.b_state, algorithm.b_schedule
    metadata = dict(method='B', qualification=algorithm.b_qualification,
        status=status, optimizer_seed=seed, controller=schedule.record(),
        global_elapsed_seconds=float(objective.time_elapsed),
        global_horizon_seconds=float(objective.max_time),
        source_fork=algorithm.b_source_fork, representation='native tight sigmoid',
        public_context=algorithm.b_public_context,
        reset_age='executed-update count; no reset or restart transitions',
        selected_pool_ids=algorithm.b_selected_pool_ids.tolist(),
        failures=list(algorithm.b_failures), checkpoint_seconds_before_write=algorithm.b_checkpoint_seconds,
        observed_best_feasible_loss=None if not np.isfinite(state.best_loss.min()) else float(state.best_loss.min()))
    directory = algorithm.b_directory
    if event is not None:
        directory = directory / 'events' / f'epoch-{event}'
    digest = write_checkpoint(directory, state, metadata)
    if event is None:
        algorithm.b_checkpoint_sha256 = digest
    algorithm.b_checkpoint_seconds += time.perf_counter() - started


def evaluate(objective, state, active, horizon):
    gradients = []
    for offset in (0, 8):
        ids = active[offset:offset+8]
        points = state.x[ids].copy()
        before = objective.log_call_count
        loss, gradient, aux = objective.vmap_value_and_grad_aux(jnp.asarray(points))
        if objective.log_call_count == before + 1:
            seconds = float(objective.time_steps[-1])
            if seconds <= horizon:
                state.observe(ids, np.asarray(loss), np.asarray(aux['is_feasible']), points)
        elif objective.log_call_count != before:
            raise ValueError('B Objective admitted an unexpected number of calls')
        gradients.append(np.asarray(gradient))
        if objective.budget_exceeded or objective.time_elapsed >= horizon:
            return None
    return np.concatenate(gradients)


def run(algorithm, objective, initial, chunk_size, random_seed):
    if chunk_size != 8 or algorithm.n_chains != 16:
        raise ValueError('B requires the declared native gradient batch8 and16-active warmup')
    if float(objective.max_time) != 14400.:
        raise ValueError('B requires the nominal14400-second Objective wall clock')
    failures = mechanism_failures(algorithm.phase_log)
    if failures:
        raise RuntimeError('B initial native phases failed: ' + '; '.join(failures))
    seed = 0 if random_seed is None else int(random_seed)
    state = State.create(initial, seed)
    algorithm.b_state = state
    algorithm.b_checkpoint_seconds = 0.
    horizon = algorithm.b_controller_horizon
    schedule = Schedule(algorithm.b_screen_end_seconds, horizon)
    algorithm.b_schedule = schedule
    algorithm.b_public_context = public_context(objective)
    chosen = algorithm.b_selected_pool_ids
    feasible = algorithm.b_screen_feasible[chosen] & (algorithm.b_screen_times[chosen] <= horizon)
    state.observe(np.arange(32), algorithm.b_screen_loss[chosen], feasible, state.x)
    config = (algorithm.b1, algorithm.b2, algorithm.eps, algorithm.grad_clip)
    last_checkpoint = float(objective.time_elapsed)
    try:
        if algorithm.b_directory is not None:
            started = time.perf_counter()
            write_screen(algorithm.b_directory, algorithm)
            algorithm.b_checkpoint_seconds += time.perf_counter()-started
        persist(algorithm, objective, seed, 'initial', event=0)
        while not objective.budget_exceeded and objective.time_elapsed < horizon:
            old_epoch = schedule.epoch
            schedule.advance(objective.time_elapsed, state)
            if schedule.epoch != old_epoch:
                persist(algorithm, objective, seed, 'allocation_boundary', event=schedule.epoch)
            active = schedule.active.copy()
            gradient = evaluate(objective, state, active, horizon)
            if gradient is None:
                break
            # LR/noise use the true Objective clock, never the qualification rotation clock.
            progress = min(1., float(objective.time_elapsed)/14400.)
            lr, sigma = rates(algorithm, progress)
            state.update(active, gradient, lr, sigma, config)
            algorithm.best_feasible_loss_algo = float(state.best_loss.min())
            if objective.time_elapsed-last_checkpoint >= 45.:
                persist(algorithm, objective, seed, 'running')
                last_checkpoint = float(objective.time_elapsed)
        schedule.advance(objective.time_elapsed, state)
        algorithm.phase_log.append(f'B epochs={schedule.epochs_entered} updates={int(state.count.sum())}')
    except Exception as error:
        algorithm.b_failures.append(f'{type(error).__name__}: {error}')
        persist(algorithm, objective, seed, 'failed')
        raise
    persist(algorithm, objective, seed, 'returned')
