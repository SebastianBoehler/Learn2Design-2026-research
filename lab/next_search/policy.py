"""Origin-stratified U admission with the unchanged native local search recipe."""
import hashlib
import time
from types import ModuleType
import numpy as np
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.patch import source_text
from lab.public_reference.screen_audit import retain
from lab.cma_population.policy import build as reference
from lab.cma_population.population import Population, centers
from lab.cma_population.protocol import GENERATIONS, ISLANDS, POPULATION, PROPOSAL_LIMIT
from .selection import select


ADMISSION_ANCHOR = '            X = jnp.asarray(C[keep])'


def quota_source(original):
    """Add one index-selection hook; actual merits and Objective stay untouched."""
    text = source_text(original, corrected=False)
    if text.count(ADMISSION_ANCHOR) != 1:
        raise ValueError('native admission source anchor is not unique')
    return text.replace(ADMISSION_ANCHOR,
        '            keep = self._quota_admission(obj, C, merits, fps)\n' + ADMISSION_ANCHOR, 1)


def load(path):
    original = path.read_text()
    text = quota_source(original)
    module = ModuleType('native_rank4_quota_admission')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':quota-admission', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), changed_expressions=6,
        correction_age_enabled=False, quota_admission=True)
    return module


def build(path, method, directory, row, seed):
    """Q overrides proposal admission; N/U/S use the existing exact control builder."""
    if method in ('N', 'U', 'S'):
        return sampled(reference(path, method, directory, row, seed), directory, row)
    if method != 'Q':
        raise ValueError('unregistered next-search method')
    module = load(path)
    algorithm = FreshAlgorithm(module)
    row['algorithm_source'] = module.source_fork
    screen, gradient = algorithm._screen_once, algorithm._chunked_vg_aux
    admission = None

    def observe_screen(obj, *args, **kwargs):
        nonlocal admission
        if admission is not None:
            raise ValueError('quota acquisition may run only once')
        before = len(obj.loss_history)
        result = screen(obj, *args, **kwargs)
        if len(result) != 3 or result[2] is None:
            raise ValueError('native screening fingerprints missing')
        candidates, merits, fingerprints = (np.asarray(value) for value in result)
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        feasible = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(candidates) != 1024 or len(losses) != 1024:
            raise ValueError('native screen incomplete')
        row['initial_screen'] = retain(directory/'initial-screen.npz', dict(
            candidates=candidates, merits=merits, losses=losses,
            feasible=feasible, fingerprints=fingerprints))
        initial = centers(candidates, merits)
        engine = Population(initial, 'U', seed)
        xs, ms, ls, fs, fps, events = [], [], [], [], [], []
        started = float(obj.time_elapsed)
        try:
            for generation in range(GENERATIONS):
                for island in range(ISLANDS):
                    if obj.budget_exceeded or obj.time_elapsed-started >= PROPOSAL_LIMIT:
                        raise ValueError('proposal work exceeds registered feasibility limit')
                    points = engine.ask(island)
                    first = len(obj.loss_history)
                    fitness, behavior = algorithm.inner._merit_chunked(obj, points, collect_fp=True)
                    fitness = np.asarray(fitness)
                    if behavior is None:
                        raise ValueError('proposal fingerprints missing')
                    values = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[first:]])
                    flags = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[first:]])
                    if len(values) != POPULATION:
                        raise ValueError('proposal evaluations not fully logged')
                    engine.tell(island, points, fitness)
                    xs.append(points.copy()); ms.append(fitness); ls.append(values)
                    fs.append(flags); fps.append(np.asarray(behavior))
                    events.append((generation, island, float(obj.time_elapsed)))
        finally:
            if xs:
                row['proposal_arrays'] = retain(directory/'proposals.npz', dict(
                    candidates=np.stack(xs), merits=np.stack(ms), losses=np.stack(ls),
                    feasible=np.stack(fs), fingerprints=np.stack(fps),
                    events=np.asarray(events), centers=initial))
                row['proposal'] = dict(generations=len(events), evaluations=sum(len(x) for x in xs),
                    seconds=float(obj.time_elapsed)-started, start_seconds=started,
                    end_seconds=float(obj.time_elapsed), method='U', strategies=engine.summary())
        whole = np.concatenate([candidates, *xs])
        scores = np.concatenate([merits, *ms])
        behavior = np.concatenate([fingerprints, *fps])
        origins = np.concatenate([np.full(1024, -1, dtype=np.int64),
            np.repeat(np.asarray(events, dtype=float)[:, 1].astype(np.int64), POPULATION)])
        choice = select(whole, scores, origins, obj.bounds)
        pool = choice['pool_indices']
        reverse = {int(source): i for i, source in enumerate(pool)}
        positions = np.array([reverse[int(i)] for i in choice['selected_indices']], dtype=np.int64)
        admission = dict(positions=positions, points=whole[pool].copy(),
                         merits=scores[pool].copy(), fingerprints=behavior[pool].copy(),
                         selected=whole[choice['selected_indices']].copy())
        row['quota_selection'] = retain(directory/'quota-selection.npz', dict(**choice,
            selected_pool_indices=positions, selected_merits=scores[choice['selected_indices']],
            pool_merits=scores[pool]))
        row['handoff_pool'] = retain(directory/'handoff-pool.npz', dict(
            candidates=whole[pool], merits=scores[pool], fingerprints=behavior[pool]))
        return whole[pool], scores[pool], behavior[pool]

    def admit(obj, candidates, merits, fingerprints):
        del obj
        if admission is None:
            raise ValueError('quota admission before complete scored acquisition')
        for actual, key in ((candidates, 'points'), (merits, 'merits'), (fingerprints, 'fingerprints')):
            np.testing.assert_array_equal(np.asarray(actual), admission[key])
        row['quota_admission_called'] = row.get('quota_admission_called', 0)+1
        if row['quota_admission_called'] != 1:
            raise ValueError('quota admission called more than once')
        return admission['positions'].copy()

    def observe_gradient(obj, candidates, *args, **kwargs):
        if 'selected_starts' not in row:
            if admission is None or row.get('quota_admission_called') != 1:
                raise ValueError('gradient before audited quota admission')
            np.testing.assert_array_equal(np.asarray(candidates), admission['selected'])
            row['selected_starts'] = retain(directory/'selected-starts.npz',
                                           dict(candidates=np.asarray(candidates)))
            row['main_started_seconds'] = float(obj.time_elapsed)
        return gradient(obj, candidates, *args, **kwargs)

    algorithm._screen_once = observe_screen
    algorithm._chunked_vg_aux = observe_gradient
    algorithm.inner._quota_admission = admit
    return sampled(algorithm, directory, row)


def sampled(algorithm, directory, row):
    """Same sparse evaluated-coordinate evidence on candidates and controls."""
    original = algorithm._chunked_vg_aux
    wave = 0
    evidence = dict(cadence=50, waves=0, incomplete_sample_waves=[], samples=[], recording_seconds=0.)
    row['trajectory_samples'] = evidence

    def observe(obj, candidates, *args, **kwargs):
        nonlocal wave
        before = int(obj.eval_count)
        result = original(obj, candidates, *args, **kwargs)
        wave += 1
        evidence['waves'] = wave
        if wave == 1 or wave % 50 == 0:
            started = time.perf_counter()
            after = int(obj.eval_count)
            if after-before != len(candidates):
                evidence['incomplete_sample_waves'].append(wave)
            else:
                loss, gradient, feasible, penalty = (np.asarray(v) for v in result)
                points = np.asarray(candidates)
                if gradient.shape != points.shape or any(v.shape != (len(points),)
                    for v in (loss, feasible, penalty)):
                    raise ValueError('sampled native evaluation shapes differ')
                arrays = dict(points=points.copy(), grad=gradient.copy(), loss=loss.copy(),
                    feasible=feasible.copy(), penalty=penalty.copy(), wave=np.asarray(wave),
                    completed_seconds=np.asarray(float(obj.time_elapsed)),
                    logged_seconds=np.asarray(float(obj.time_steps[-1])),
                    eval_count_before=np.asarray(before), eval_count_after=np.asarray(after))
                evidence['samples'].append(retain(directory/f'trajectory-{wave:06d}.npz', arrays))
            evidence['recording_seconds'] += time.perf_counter()-started
        return result

    algorithm._chunked_vg_aux = observe
    return algorithm
