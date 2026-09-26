"""Exact 32-update refinement before admission to the submitted mixed-age search."""
import hashlib
from pathlib import Path
from types import ModuleType
import numpy as np
import jax
import jax.numpy as jnp
from lab.cma_population.population import centers
from lab.public_reference.screen_audit import retain
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.mixed import source_text as mixed_source
from .refine_audit import checked, evaluate, validate, verify

REFERENCE_SHA = '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'
UPDATES, CANDIDATES = 32, 128


def source_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != REFERENCE_SHA:
        raise ValueError('refinement requires the frozen attributed reference')
    text = mixed_source(original)
    changes = [
        ('        m = jnp.zeros_like(X)\n        v = jnp.zeros_like(X)\n'
         '        best_x = np.array(X)  # per-chain best (unbounded)\n'
         '        best_merit = np.full(B, np.inf)',
         '        X, m, v, best_x, best_merit, key = self._refine_acquire(\n'
         '            obj, C, merits, fps, key, cs)'),
        ('        step = 0\n        t0 = time.perf_counter()',
         '        step = 32\n        t0 = time.perf_counter()'),
        ('        self.correction_age = CorrectionAge(B, corrected=True)',
         '        self.correction_age = CorrectionAge(B, corrected=True)\n'
         '        self.correction_age.ages[:] = 32\n'
         '        self.correction_age.global_step = 32'),
    ]
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('refinement source anchor is not unique')
        text = text.replace(before, after, 1)
    return text


def spread(fingerprints, pool, chosen, count):
    """Stable max-min choices; existing choices are distance anchors, never repeated."""
    features = np.asarray(fingerprints, dtype=np.float64)
    pool, chosen = list(map(int, pool)), list(map(int, chosen))
    usable = np.array(sorted(set(pool + chosen)), dtype=int)
    values = features[usable]
    if not np.isfinite(values).all() or len(set(pool)-set(chosen)) < count:
        raise ValueError('insufficient finite fingerprint candidates')
    scale = values.std(axis=0)
    scale[scale < 1e-12] = 1.
    normalized = features / scale
    result = []
    for _ in range(count):
        remaining = np.array([i for i in pool if i not in chosen], dtype=int)
        if chosen:
            distance = np.min(np.sum((normalized[remaining, None] - normalized[chosen])**2, axis=2), axis=1)
            index = int(remaining[np.lexsort((remaining, -distance))[0]])
        else:
            index = int(remaining[0])
        chosen.append(index)
        result.append(index)
    return np.asarray(result, dtype=np.int64)


def admit(scores, feasible, fingerprints, origins, clocks):
    eligible = np.isfinite(scores) & np.isfinite(fingerprints).all(axis=1)
    order = np.lexsort((np.arange(len(scores)), scores, ~feasible))
    order = order[eligible[order]]
    chosen = []
    for origin in (0, 1):
        for clock in (0, 1):
            cell = [i for i in order if origins[i] == origin and clocks[i] == clock]
            if len(cell) < 2:
                raise ValueError('insufficient eligible origin-clock cell')
            chosen.extend(cell[:2])
    for clock in (0, 1):
        pool = [i for i in order if clocks[i] == clock and i not in chosen][:64]
        chosen.extend(spread(fingerprints, pool, chosen, 4).tolist())
    by_clock = [[i for i in chosen if clocks[i] == clock] for clock in (0, 1)]
    return np.asarray(by_clock, dtype=np.int64).T.reshape(-1)


def update(inner, x, m, v, gradient, step, progress, key):
    """Same ordered quiet Adam expressions as S; no acquisition replacements."""
    g = jnp.where(jnp.isfinite(gradient), gradient, 0.)
    g = g * jnp.minimum(1., inner.grad_clip / (jnp.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
    m = inner.b1*m + (1-inner.b1)*g
    v = inner.b2*v + (1-inner.b2)*g*g
    mh, vh = m/(1-inner.b1**step), v/(1-inner.b2**step)
    lr = inner.lr*(inner.lr_final_frac + (1-inner.lr_final_frac)*(1-progress))
    x = x - lr*mh/(jnp.sqrt(vh)+inner.eps)
    key, sub = jax.random.split(key)
    x = x + 0.*jax.random.normal(sub, x.shape)
    return x, m, v, key


def initial(candidates, merits, fingerprints, seed):
    eligible = np.isfinite(merits) & np.isfinite(fingerprints).all(axis=1)
    order = np.argsort(merits, kind='stable')
    order = order[eligible[order]]
    if len(order) < 256:
        raise ValueError('refinement requires 256 eligible native screen points')
    native = np.r_[order[:32], spread(fingerprints, order[32:256], order[:32], 32)]
    initial_centers = centers(candidates, merits)
    proposals = np.concatenate([center + .4*np.random.RandomState(seed+i).randn(16, candidates.shape[1])
                                for i, center in enumerate(initial_centers)])
    return native, initial_centers, proposals


def acquire(inner, obj, candidates, merits, fingerprints, key, chunk, directory, row, seed):
    checked(obj)
    native, initial_centers, proposals = initial(candidates, merits, fingerprints, seed)
    row['proposal'] = dict(method='fixed_sigma_0.4', expected_evaluations=64, evaluations=0,
                           centers=4, seed=int(seed), start_seconds=float(obj.time_elapsed))
    evaluate(inner, obj, jnp.asarray(proposals), None, None, inner.screen_chunk, directory, row, 'proposals', False)
    row['proposal'].update(evaluations=64, end_seconds=float(obj.time_elapsed))
    x = jnp.asarray(np.concatenate([candidates[native], proposals]))
    m, v = jnp.zeros_like(x), jnp.zeros_like(x)
    origins, clocks = np.repeat([0, 1], 64), np.arange(CANDIDATES) % 2
    source_ids = np.r_[native, np.arange(1024, 1088)]
    row['refinement_candidates'] = retain(directory/'refinement-candidates.npz', dict(
        candidates=np.asarray(x), origins=origins, clocks=clocks, source_ids=source_ids,
        centers=initial_centers, proposal_center=np.repeat(np.arange(4), 16)))
    best_x = np.array(x)
    best_merit = np.full(CANDIDATES, np.inf)
    best_feasible, best_penalized = best_merit.copy(), best_merit.copy()
    mechanism = row['method_mechanism']
    for step in range(UPDATES+1):
        result = evaluate(inner, obj, x, m, v, chunk, directory, row, f'round-{step:02d}', True)
        loss, flags, penalty = result['loss'], result['feasible'], result['penalty']
        merit = np.where(flags, loss, 1e3+penalty)
        merit = np.where(np.isfinite(merit), merit, np.inf)
        better = merit < best_merit
        best_x[better], best_merit[better] = np.asarray(x)[better], merit[better]
        best_feasible = np.minimum(best_feasible, np.where(flags & np.isfinite(loss), loss, np.inf))
        best_penalized = np.minimum(best_penalized, merit)
        mechanism['completed_rounds'] = step+1
        if step < UPDATES:
            progress = float(obj.budget_progress_fraction)
            if not 0 <= progress < 1800/14400 + 1e-3:
                raise ValueError('acquisition requires the nominal 14400-second schedule')
            mechanism['update_progress'].append(progress)
            x, m, v, key = update(inner, x, m, v, jnp.asarray(result['gradient']), step+1, progress, key)
    has_feasible = np.isfinite(best_feasible)
    scores = np.where(has_feasible, best_feasible, best_penalized)
    keep = admit(scores, has_feasible, result['fingerprints'], origins, clocks)
    row['handoff_state'] = retain(directory/'handoff-state.npz', dict(
        selected_indices=keep, candidates=np.asarray(x)[keep], m=np.asarray(m)[keep], v=np.asarray(v)[keep],
        best_x=best_x[keep], best_merit=best_merit[keep], scores=scores, has_feasible=has_feasible,
        clocks=clocks[keep], origins=origins[keep], ages=np.full(16, UPDATES, dtype=np.int64),
        global_step=np.asarray(UPDATES), key_data=np.asarray(jax.random.key_data(key))))
    row['selected_starts'] = retain(directory/'selected-starts.npz', dict(candidates=np.asarray(x)[keep]))
    checked(obj)
    mechanism.update(status='complete', completed_updates=UPDATES, acquisition_seconds=float(obj.time_elapsed),
                     gradient_evaluations=4224, value_evaluations=1088, handoff_global_step=UPDATES)
    inner.phase_log.append(f'refine: 128 candidates, 32 updates, acquired in {obj.time_elapsed:.1f}s')
    return x[keep], m[keep], v[keep], best_x[keep], best_merit[keep], key


class RefineAlgorithm(FreshAlgorithm):
    def optimize(self, *args, **kwargs):
        if self.used:
            raise ValueError('refinement worker objects are single-use')
        return super().optimize(*args, **kwargs)


def build(reference_path, directory, row, seed):
    reference_path, directory = Path(reference_path), Path(directory)
    original = reference_path.read_text()
    text = source_text(original)
    module = ModuleType('native_rank4_refine_before_admission')
    module.__file__ = str(reference_path)
    exec(compile(text, str(reference_path)+':refine', 'exec'), module.__dict__)
    algorithm = RefineAlgorithm(module)
    inner = algorithm.inner
    if (inner.noise0, inner.noise_final, inner.decay_onset, inner.tr_window_prog,
            inner.es_frac, inner.sigma_ladder, inner.polyak_ema) != (0.,)*7:
        raise ValueError('refinement kernel does not support this reference configuration')
    if (inner.b1, inner.b2, inner.lr, inner.lr_final_frac, inner.grad_clip, inner.eps) != (.9,.99,.2,.1,1.,1e-8):
        raise ValueError('refinement Adam constants differ')
    row['algorithm_source'] = dict(original_sha256=REFERENCE_SHA,
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), correction_age_enabled='mixed',
        refine_before_admission=True, changed_expressions=8)
    row['method_mechanism'] = dict(status='acquiring', acquisition_limit_seconds=1800,
        nominal_seconds=14400, candidate_count=CANDIDATES, completed_rounds=0,
        update_progress=[], records=[])
    screen, gradient = inner._screen_once, inner._chunked_vg_aux

    def observe_screen(obj, *args, **kwargs):
        if 'initial_screen' in row:
            raise ValueError('refinement requires one native screen')
        before = len(obj.loss_history)
        candidates, merits, fingerprints = screen(obj, *args, **kwargs)
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        flags = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if fingerprints is None or len(candidates) != 1024 or len(losses) != 1024:
            raise ValueError('native acquisition screen is incomplete')
        row['initial_screen'] = retain(directory/'initial-screen.npz', dict(
            candidates=candidates, merits=merits, fingerprints=fingerprints, losses=losses, feasible=flags))
        checked(obj)
        return candidates, merits, fingerprints

    def observe_gradient(obj, candidates, *args, **kwargs):
        first = 'main_started_seconds' not in row
        before = int(obj.eval_count)
        if first:
            with np.load(directory/'handoff-state.npz', allow_pickle=False) as data:
                np.testing.assert_array_equal(np.asarray(candidates), data['candidates'])
            if inner.correction_age.global_step != UPDATES:
                raise ValueError('incorrect continuation correction clock')
            row['main_started_seconds'] = float(obj.time_elapsed)
        result = gradient(obj, candidates, *args, **kwargs)
        if first:
            loss, grad, feasible, penalty = (np.asarray(value) for value in result)
            row['first_continuation'] = retain(directory/'first-continuation.npz', dict(
                candidates=np.asarray(candidates), loss=loss, gradient=grad, feasible=feasible, penalty=penalty,
                eval_counts=np.asarray([before, int(obj.eval_count)]),
                ages=inner.correction_age.ages.copy(), global_step=np.asarray(inner.correction_age.global_step)))
        return result

    inner._screen_once, inner._chunked_vg_aux = observe_screen, observe_gradient
    inner._refine_acquire = lambda obj, c, m, f, key, chunk: acquire(
        inner, obj, c, m, f, key, chunk, directory, row, seed)
    return algorithm
