"""GraviTune's optimizer (GraviTune-Dataset campaign configs) as a dfbench OptimizationAlgorithm.

Recovered from the 5,901 GraviTune-Dataset experiment_data records (commit 75608e0) and the public
Differometor reference loop (README / examples/voyager_optimization.py); the GraviTune campaign code itself
is not public. docs/research/2026-10-21-gravitune-optimizer-baseline.md has the config table and the
inferred semantics. One run:

  1. initial guess: initial_guess_pool_size raw vectors ~ U(-initialization_range, +initialization_range)
     (unbounded = sigmoid pre-image, the dataset's own mapping), keep the lowest loss;
  2. optax.chain(clip_by_global_norm(clipping_threshold), adam(lr)) on the objective loss; plain Adam
     (optimizer_algorithm None/'adam') or NA-Adam ('na_adam': dfbench NAAdamGD noise semantics);
  3. staircase LR (adaptive_learning_rate): lr *= lr_reduction at lr_reduction_frequency evenly spaced
     iterations of max_iterations (inferred; off in the baseline config);
  4. stop after convergence_iterations without loss < best - loss_improvement_threshold, or max_iterations.
Runs repeat from fresh pools (the campaigns' number_of_runs) until the Objective budget is spent.
Every evaluation goes through the logged Objective (pool: vmap_value in chunks of pool_chunk; the chunking
changes speed only, not the algorithm).
"""
import time

import jax
import jax.numpy as jnp
import numpy as np
import optax
from dfbench import OptimizationAlgorithm

# Dominant config behind GraviTune's best band designs and broadband re-optimisations (doc table).
BASELINE = dict(optimizer_algorithm='adam', learning_rate=0.1, clipping_threshold=1.0, adaptive_learning_rate=False,
                lr_reduction=0.9, lr_reduction_frequency=2, max_iterations=100000, convergence_iterations=10000,
                loss_improvement_threshold=0.0, initial_guess_pool_size=1000, initialization_range=10.0,
                noise_std_start=0.08, noise_std_end=0.0, noise_schedule='exponential', noise_injection='update',
                noise_anneal_iters=5000, noise_cap_relative_to_update=0.25, noise_cap_start_iter=0,
                noise_clip_norm=None)


def anneal_sigma(progress, s0, s1, schedule):
    """dfbench NAAdamGD._anneal_sigma: linear or geometric decay from s0 to s1 over progress in [0, 1]."""
    p = min(max(float(progress), 0.0), 1.0)
    if schedule == 'linear':
        return s0 + (s1 - s0) * p
    if s0 <= 0.0:
        return 0.0
    return s0 * (max(s1, 1e-12) / max(s0, 1e-12)) ** p


def staircase_lr(it, cfg):
    """Base LR times lr_reduction per decay event passed; events at k*max_iter/(freq+1), k = 1..freq."""
    if not cfg['adaptive_learning_rate'] or not cfg['lr_reduction_frequency']:
        return cfg['learning_rate']
    step = cfg['max_iterations'] / (cfg['lr_reduction_frequency'] + 1)
    k = min(int(it // step), int(cfg['lr_reduction_frequency']))
    return cfg['learning_rate'] * cfg['lr_reduction'] ** k


def _scale_to(v, max_norm):
    return v * jnp.minimum(1.0, max_norm / (jnp.linalg.norm(v) + 1e-12))


class GraviTuneAdam(OptimizationAlgorithm):
    algorithm_str = 'gravitune_adam'

    def __init__(self, pool_chunk=8, **overrides):
        unknown = set(overrides) - set(BASELINE)
        if unknown:
            raise TypeError(f'unknown GraviTune config keys: {sorted(unknown)}')
        self.cfg = dict(BASELINE, **overrides)
        if self.cfg['optimizer_algorithm'] not in ('adam', 'na_adam'):
            raise ValueError('optimizer_algorithm must be adam or na_adam')
        self.pool_chunk = int(pool_chunk)
        self.phase_log, self.runs, self.stats = [], [], {}

    def _log(self, msg):
        self.phase_log.append(f'{time.monotonic() - self.t0:9.1f}s {msg}')

    def _initial_guess(self, obj, n):
        c = self.cfg
        raw = self.rng.uniform(-c['initialization_range'], c['initialization_range'],
                               (int(c['initial_guess_pool_size']), n))
        best_l, best_x, done = np.inf, None, 0
        for i in range(0, len(raw), self.pool_chunk):
            if obj.budget_exceeded:
                break
            chunk = raw[i:i + self.pool_chunk]
            pad = self.pool_chunk - len(chunk)  # fixed batch shape: one compiled vmap (padded rows count as evals)
            x = np.concatenate([chunk, np.repeat(chunk[-1:], pad, 0)]) if pad else chunk
            loss = np.asarray(obj.vmap_value(jnp.asarray(x)), float)[:len(chunk)]
            loss = np.where(np.isfinite(loss), loss, np.inf)
            done += len(chunk)
            k = int(np.argmin(loss))
            if loss[k] < best_l:
                best_l, best_x = float(loss[k]), chunk[k]
        if best_x is None:  # budget ran out before any finite pool row
            best_x = raw[0]
        return jnp.asarray(best_x), best_l, done

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs:
            raise TypeError(f'unexpected keyword arguments: {sorted(kwargs)}')
        c, obj = self.cfg, objective
        seed = 0 if random_seed is None else int(random_seed)
        _, key = self.prepare(obj, unbounded=True, random_seed=seed)
        self.rng, self.t0 = np.random.default_rng(seed), time.monotonic()
        self.phase_log.clear(); self.runs = []
        n = obj.n_params
        opt = optax.chain(optax.clip_by_global_norm(c['clipping_threshold']),
                          optax.inject_hyperparams(optax.adam)(learning_rate=c['learning_rate']))
        update = jax.jit(opt.update)
        obj.warmup_value_and_grad()
        obj.warmup_vmap_value(batch_size=self.pool_chunk)  # compile the pool batch shape before the clock
        x0 = jnp.zeros(n); jax.block_until_ready(update(x0, opt.init(x0), x0))
        obj.start_logging()
        na = c['optimizer_algorithm'] == 'na_adam'
        pool_evals = steps = 0
        while not obj.budget_exceeded:
            params, pool_best, k = self._initial_guess(obj, n)
            pool_evals += k
            state, best, since, it, stop = opt.init(params), np.inf, 0, 0, 'budget'
            while not obj.budget_exceeded:
                if it >= c['max_iterations']:
                    stop = 'max_iterations'; break
                if c['adaptive_learning_rate']:
                    hp = state[1].hyperparams
                    hp['learning_rate'] = jnp.asarray(staircase_lr(it, c), hp['learning_rate'].dtype)
                loss, grads = obj.value_and_grad(params)
                loss = float(loss)
                if loss < best - c['loss_improvement_threshold']:
                    best, since = loss, 0
                else:
                    since += 1
                updates, state = update(grads, state, params)
                if na:
                    sigma = anneal_sigma(it / max(1, c['noise_anneal_iters']), c['noise_std_start'],
                                         c['noise_std_end'], c['noise_schedule'])
                    if sigma > 0:
                        key, sub = jax.random.split(key)
                        noise = jax.random.normal(sub, params.shape) * sigma
                        if c['noise_clip_norm'] is not None:
                            noise = _scale_to(noise, c['noise_clip_norm'])
                        if c['noise_cap_relative_to_update'] is not None and it >= c['noise_cap_start_iter']:
                            noise = _scale_to(noise, c['noise_cap_relative_to_update'] * jnp.linalg.norm(updates))
                        if c['noise_injection'] == 'update':
                            updates = updates + noise
                        else:
                            params = params + noise
                params = optax.apply_updates(params, updates)
                it += 1; steps += 1
                if since > c['convergence_iterations']:
                    stop = 'converged'; break
            self.runs.append(dict(pool_evals=k, pool_best=pool_best, iterations=it, best_loss=best, stop=stop,
                                  end_s=float(obj.time_elapsed)))
            self._log(f'run {len(self.runs) - 1}: pool {k} best {pool_best:.4f} -> {best:.4f} after {it} it ({stop})')
        self.stats = dict(runs=len(self.runs), pool_evals=pool_evals, adam_steps=steps, fused_evals=0)
        return obj.best_params
