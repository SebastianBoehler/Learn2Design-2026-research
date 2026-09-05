"""Future parallel archive Adam, preserving EXP085 arithmetic with durable checkpoints."""
import math
import time
import jax.numpy as jnp
import numpy as np


def adam(params, grads, first, second, steps):
    norms = jnp.linalg.norm(grads, axis=1, keepdims=True)
    clipped = grads * jnp.minimum(1., 1. / jnp.maximum(norms, 1e-12))
    first, second = .9 * first + .1 * clipped, .999 * second + .001 * clipped ** 2
    steps = steps + 1
    params = params - .2 * (first / (1. - .9 ** steps[:, None])) / (
        jnp.sqrt(second / (1. - .999 ** steps[:, None])) + 1e-8)
    return params, first, second, steps


def optimize(objective, initial, persist):
    params = jnp.asarray(initial)
    n = len(initial)
    first, second = jnp.zeros_like(params), jnp.zeros_like(params)
    steps = jnp.zeros(n, dtype=jnp.int32)
    best = np.full(n, np.inf)
    archives = np.asarray(initial).copy()
    trace, resets, reset_index = [], [], 0
    checkpoint_at = 60.
    warmup_started = time.monotonic()
    objective.warmup_vmap_value_and_grad_aux(batch_size=n)
    warmup_seconds = time.monotonic() - warmup_started
    if objective.eval_count != 0:
        raise ValueError('warmup evaluated')
    objective.start_logging()
    while not objective.budget_exceeded:
        progress = objective.time_elapsed / objective.max_time
        if reset_index < 2 and progress >= (.2, .6)[reset_index]:
            mask = np.isfinite(best)
            if not mask.any():
                raise ValueError('reset without feasible archive')
            params = jnp.where(mask[:, None], archives, params)
            first, second = jnp.where(mask[:, None], 0., first), jnp.where(mask[:, None], 0., second)
            steps = jnp.where(mask, 0, steps)
            resets.append({'fraction': (.2, .6)[reset_index], 'seconds': float(objective.time_elapsed),
                           'chains': np.flatnonzero(mask).tolist()})
            reset_index += 1
        before = objective.eval_count
        values, grads, aux = objective.vmap_value_and_grad_aux(params)
        accepted = objective.eval_count - before
        if accepted == 0 and objective.budget_exceeded:
            break
        if accepted != n:
            raise ValueError('incomplete batch accounting')
        losses = np.asarray(values).reshape(n)
        feasible = np.asarray(aux['is_feasible']).reshape(n).astype(bool) & np.isfinite(losses)
        improved = feasible & (losses < best)
        best[improved], archives[improved] = losses[improved], np.asarray(params)[improved]
        trace.append({'seconds': float(np.asarray(objective.time_steps[-1]).reshape(-1)[-1]),
                      'losses': [float(x) if math.isfinite(x) else None for x in losses],
                      'feasible': feasible.tolist()})
        if not np.isfinite(np.asarray(grads)).all():
            raise ValueError('nonfinite gradient')
        params, first, second, steps = adam(params, grads, first, second, steps)
        if objective.time_elapsed >= checkpoint_at:
            persist({'status': 'partial', 'trace': trace, 'resets': resets,
                     'eval_count': objective.eval_count,
                     'scored_seconds': float(objective.time_elapsed)})
            checkpoint_at = float(objective.time_elapsed) + 60.

    return {'warmup_seconds': warmup_seconds, 'trace': trace, 'resets': resets, 'eval_count': objective.eval_count,
            'scored_seconds': float(objective.time_elapsed),
            'chain_best': [float(x) if math.isfinite(x) else None for x in best]}
