"""Archive Adam for a shared prefix and matched single or branched tails."""
import hashlib
import math
import time
import jax.numpy as jnp
import numpy as np
from lab.parallel_optimizer import adam
from . import protocol
from .allocation import decision


def array_hash(array):
    return hashlib.sha256(np.asarray(array, dtype=np.float64).tobytes()).hexdigest()


def branches(archive, seed):
    noise = np.random.default_rng(seed).normal(size=(4, len(archive)))
    return np.asarray(archive) + noise * np.asarray(protocol.BRANCH_SIGMAS)[:, None]


def optimize(obj, initial, persist, inherited=None, branch_seed=None, adaptive=False, wide=False):
    n = len(initial)
    started = time.monotonic()
    obj.warmup_vmap_value_and_grad_aux(batch_size=n)
    warmup = time.monotonic() - started
    if obj.eval_count != 0:
        raise ValueError('warmup evaluated')
    obj.start_logging()
    if inherited is not None:
        if wide:
            initial = np.asarray(initial).copy()
            initial[0] = inherited['params']
        else:
            initial = ([inherited['params']] if n == 1
                       else branches(inherited['params'], branch_seed))
    params = jnp.asarray(initial)
    first, second = jnp.zeros_like(params), jnp.zeros_like(params)
    steps = jnp.zeros(n, dtype=jnp.int32)
    best = np.full(n, np.inf if inherited is None else inherited['loss'])
    archive = np.asarray(initial).copy() if inherited is None else np.tile(inherited['params'], (n, 1))
    trace, resets, reset_index, checkpoint = [], [], 0, 60.
    allocation_events, allocation_index = [], 0
    previous = best.copy()
    rng = np.random.default_rng(branch_seed)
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
        if adaptive and allocation_index < 4 and progress >= (.2, .4, .6, .8)[allocation_index]:
            choice = decision(best, previous)
            event = {'fraction': (.2, .4, .6, .8)[allocation_index],
                     'seconds': float(obj.time_elapsed), 'choice': choice,
                     'best': best.tolist(), 'previous': previous.tolist()}
            if choice is not None:
                donor, recipient = choice['donor'], choice['recipient']
                sigma = .05 * (1 - event['seconds'] / obj.max_time)
                candidate = archive[donor] + rng.normal(size=params.shape[1]) * sigma
                event.update(donor_params=archive[donor].tolist(), candidate=candidate.tolist(),
                             sigma=sigma, candidate_sha256=array_hash(candidate))
                params = params.at[recipient].set(candidate)
                first, second = first.at[recipient].set(0), second.at[recipient].set(0)
                steps = steps.at[recipient].set(0)
            allocation_events.append(event)
            previous = best.copy()
            allocation_index += 1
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
        if obj.time_elapsed >= checkpoint:
            persist({'status': 'partial', 'trace': trace, 'eval_count': obj.eval_count,
                     'scored_seconds': float(obj.time_elapsed)})
            checkpoint = float(obj.time_elapsed) + 60.
    if not np.isfinite(best).any():
        raise ValueError('no feasible archive')
    winner = int(np.argmin(best))
    return {'allocation_events': allocation_events, 'trace': trace, 'resets': resets, 'eval_count': obj.eval_count,
            'scored_seconds': float(obj.time_elapsed), 'warmup_seconds': warmup,
            'chain_best': [float(x) if math.isfinite(x) else None for x in best],
            'best': {'loss': float(best[winner]), 'params': archive[winner].tolist()},
            'initial_params': np.asarray(initial).tolist(), 'initial_sha256': array_hash(initial), 'archive_sha256': array_hash(archive)}
