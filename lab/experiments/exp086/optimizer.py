"""Matched archive Adam tails; only annealed parameter noise differs."""
import hashlib
import math
import time
import jax.numpy as jnp
import numpy as np
from lab.parallel_optimizer import adam
from . import protocol


def array_hash(array):
    return hashlib.sha256(np.asarray(array, dtype=np.float64).tobytes()).hexdigest()


def branches(archive, seed):
    noise = np.random.default_rng(seed).normal(size=(4, len(archive)))
    return np.asarray(archive) + noise * np.asarray(protocol.BRANCH_SIGMAS)[:, None]


def optimize(obj, initial, noise_sigmas, seed, persist, inherited=None):
    params = jnp.asarray(initial)
    n = len(initial)
    first, second = jnp.zeros_like(params), jnp.zeros_like(params)
    steps = jnp.zeros(n, dtype=jnp.int32)
    best = np.full(n, np.inf if inherited is None else inherited['loss'])
    archive = np.asarray(initial).copy() if inherited is None else np.tile(inherited['params'], (n, 1))
    rng = np.random.default_rng(seed)
    trace, resets, reset_index, checkpoint = [], [], 0, 60.
    started = time.monotonic()
    obj.warmup_vmap_value_and_grad_aux(batch_size=n)
    warmup = time.monotonic() - started
    if obj.eval_count != 0:
        raise ValueError('warmup evaluated')
    obj.start_logging()
    while not obj.budget_exceeded:
        progress = obj.time_elapsed / obj.max_time
        if reset_index < 2 and progress >= (.2, .6)[reset_index]:
            mask = np.isfinite(best)
            if not mask.any():
                raise ValueError('reset without feasible archive')
            params = jnp.where(mask[:, None], archive, params)
            first, second = jnp.where(mask[:, None], 0., first), jnp.where(mask[:, None], 0., second)
            steps = jnp.where(mask, 0, steps)
            resets.append({'fraction': (.2, .6)[reset_index], 'seconds': float(obj.time_elapsed)})
            reset_index += 1
        before = obj.eval_count
        values, grads, aux = obj.vmap_value_and_grad_aux(params)
        accepted = obj.eval_count - before
        if accepted == 0 and obj.budget_exceeded:
            break
        if accepted != n:
            raise ValueError('incomplete batch accounting')
        losses = np.asarray(values).reshape(n)
        feasible = np.asarray(aux['is_feasible']).reshape(n).astype(bool) & np.isfinite(losses)
        improved = feasible & (losses < best)
        best[improved], archive[improved] = losses[improved], np.asarray(params)[improved]
        trace.append({'seconds': float(np.asarray(obj.time_steps[-1]).reshape(-1)[-1]),
                      'losses': [float(x) if math.isfinite(x) else None for x in losses],
                      'feasible': feasible.tolist()})
        if not np.isfinite(np.asarray(grads)).all():
            raise ValueError('nonfinite gradient')
        params, first, second, steps = adam(params, grads, first, second, steps)
        scale = math.sqrt(max(0., 1. - obj.time_elapsed / obj.max_time))
        if any(noise_sigmas):
            params = params + rng.normal(size=params.shape) * np.asarray(noise_sigmas)[:, None] * scale
        if obj.time_elapsed >= checkpoint:
            persist({'status': 'partial', 'trace': trace, 'eval_count': obj.eval_count,
                     'scored_seconds': float(obj.time_elapsed)})
            checkpoint = float(obj.time_elapsed) + 60.
    if not np.isfinite(best).any():
        raise ValueError('no feasible archive')
    winner = int(np.argmin(best))
    return {'trace': trace, 'resets': resets, 'eval_count': obj.eval_count,
            'noise_sigmas': list(noise_sigmas), 'noise_seed': seed,
            'scored_seconds': float(obj.time_elapsed), 'warmup_seconds': warmup,
            'chain_best': [float(x) if math.isfinite(x) else None for x in best],
            'best': {'loss': float(best[winner]), 'params': archive[winner].tolist()},
            'initial_sha256': array_hash(initial), 'archive_sha256': array_hash(archive)}
