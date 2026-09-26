"""Protected 8-native/8-fixed-proposal admission into the submitted mixed-age solver."""
import hashlib
from types import ModuleType
import numpy as np
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.mixed import source_text as submitted_source
from lab.public_reference.screen_audit import retain
from lab.cma_population.population import Population, centers
from lab.cma_population.protocol import GENERATIONS, ISLANDS, POPULATION, PROPOSAL_LIMIT
from .portfolio_audit import Audit


def select(candidates, merits, fingerprints):
    """Per source: four best real merits, then four farthest behavioral points."""
    x, score, fp = map(np.asarray, (candidates, merits, fingerprints))
    if len(x) != 9216 or score.shape != (9216,) or len(fp) != len(x) or fp.ndim != 2:
        raise ValueError('portfolio requires complete native and U acquisition')
    chosen = []
    for indices in (np.arange(1024), np.arange(1024, 9216)):
        valid = np.isfinite(score[indices]) & np.isfinite(x[indices]).all(axis=1) & np.isfinite(fp[indices]).all(axis=1)
        eligible = indices[valid]
        if len(eligible) < 8:
            raise ValueError('source has fewer than eight finite eligible points')
        order = eligible[np.argsort(score[eligible], kind='stable')]
        best, remaining = list(order[:4]), order[4:68]
        shortlist = np.concatenate([order[:4], remaining])
        sd = fp[shortlist].std(axis=0)
        sd[sd < 1e-12] = 1.
        distance = np.linalg.norm((fp[remaining, None, :]-fp[best][None, :, :])/sd, axis=-1).min(axis=1)
        for _ in range(4):
            pick = int(np.argmax(distance))
            best.append(int(remaining[pick]))
            distance = np.minimum(distance, np.linalg.norm((fp[remaining]-fp[remaining[pick]])/sd, axis=1))
            distance[np.isin(remaining, best)] = -np.inf
        chosen.extend(best)
    return np.asarray(chosen, dtype=np.int64)


def source_text(original):
    """The submitted optimizer is unchanged; insert admission and observational hooks."""
    text = submitted_source(original)
    changes = [
        ('            X = jnp.asarray(C[keep])',
         '            keep = self._portfolio_admission(obj, C, merits, fps)\n            X = jnp.asarray(C[keep])'),
        ('            losses_np = np.asarray(losses, dtype=np.float64)',
         '            self._portfolio.evaluated(step, obj, X, m, v, self.correction_age.ages,\n'
         '                best_x, best_merit, losses, grads, feas_j, pen_j)\n'
         '            losses_np = np.asarray(losses, dtype=np.float64)'),
        ('                    order = np.argsort(score)',
         '                    self._portfolio.state("selection-before", step, obj, X, m, v,\n'
         '                        self.correction_age.ages, best_x, best_merit)\n'
         '                    order = np.argsort(score)'),
        ('                        Xnp[worst_s] = best_x[elite_s[: len(worst_s)]] + 0.05 * rng.standard_normal((len(worst_s), n))',
         '                        Xnp[worst_s] = best_x[elite_s[: len(worst_s)]] + 0.05 * rng.standard_normal((len(worst_s), n))\n'
         '                        self._portfolio.selection(step, worst_s, elite_s[:len(worst_s)])'),
        ('                    self.correction_age.clear("selection",\n                        replaced if self.select_keep_moments else np.arange(B), step, prog)',
         '                    self.correction_age.clear("selection",\n                        replaced if self.select_keep_moments else np.arange(B), step, prog)\n'
         '                    self._portfolio.state("selection-after", step, obj, X, m, v,\n'
         '                        self.correction_age.ages, best_x, best_merit)'),
        ('                    ws = self._ws_index\n                    Xnp',
         '                    self._portfolio.state("kick-before", step, obj, X, m, v,\n'
         '                        self.correction_age.ages, best_x, best_merit, kick_idx=kick_idx)\n'
         '                    ws = self._ws_index\n                    Xnp'),
        ('                                self._mark_donor(cand_donors[pick])',
         '                                self._mark_donor(cand_donors[pick])\n'
         '                                self._portfolio.donor(step, ci, cand_donors[pick])'),
        ('                    self._chain_kick_prog[kick_idx] = prog',
         '                    self._chain_kick_prog[kick_idx] = prog\n'
         '                    self._portfolio.state("kick-after", step, obj, X, m, v,\n'
         '                        self.correction_age.ages, best_x, best_merit, kick_idx=kick_idx)'),
        ('                        Xnp[i] = np.asarray(_to_unbounded(rb[None, :]))[0]',
         '                        Xnp[i] = np.asarray(_to_unbounded(rb[None, :]))[0]\n'
         '                    self._portfolio.rescue(step, i, np.isfinite(best_merit[i]))'),
        ('            if np.any(bad):\n                Xnp',
         '            if np.any(bad):\n'
         '                self._portfolio.state("rescue-before", step, obj, X, m, v,\n'
         '                    self.correction_age.ages, best_x, best_merit)\n                Xnp'),
        ('                X = jnp.asarray(Xnp)\n\n            # --- Polyak',
         '                X = jnp.asarray(Xnp)\n'
         '                self._portfolio.state("rescue-after", step, obj, X, m, v,\n'
         '                    self.correction_age.ages, best_x, best_merit)\n\n            # --- Polyak'),
    ]
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('portfolio source anchor differs: '+before[:60])
        text = text.replace(before, after, 1)
    return text


def load(path):
    original = path.read_text()
    text = source_text(original)
    module = ModuleType('native_rank4_protected_portfolio')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':protected-portfolio', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        submitted_fork_sha256=hashlib.sha256(submitted_source(original).encode()).hexdigest(),
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), correction_age_enabled='mixed',
        source_populations=[list(range(8)), list(range(8, 16))])
    return module


def build(path, directory, row, seed):
    module = load(path)
    algorithm = FreshAlgorithm(module)
    inner = algorithm.inner
    expected = dict(n_chains=16, deme2_frac=.5, deme_select='within', crossover_frac=0.,
        es_frac=0., polyak_ema=0., kick_mode='donor', kick_diverse=True, select_keep_moments=False,
        polish_start=0.)
    if any(getattr(inner, name) != value for name, value in expected.items()):
        raise ValueError('submitted source partition or supported restart configuration differs')
    inner._portfolio = Audit(directory, row)
    row['algorithm_source'] = module.source_fork
    row['method_mechanism'] = dict(method='PORTFOLIO', expected_native=1024, expected_proposals=8192,
        admission_complete=False, protected_population_sizes=[8, 8], corrected_per_population=[4, 4])
    row['portfolio_semantics'] = dict(native_slots=list(range(8)), proposal_slots=list(range(8, 16)),
        native_kicks='submitted adaptive deme0', proposal_kicks='submitted scheduled deme1',
        corrected_slots=list(range(0, 16, 2)), selection='four best then four max-min standardized fingerprints per source')
    screen, gradient = algorithm._screen_once, algorithm._chunked_vg_aux
    admission = None

    def acquire(obj, *args, **kwargs):
        nonlocal admission
        if admission is not None:
            raise ValueError('portfolio acquisition may run only once')
        before = len(obj.loss_history)
        result = screen(obj, *args, **kwargs)
        if len(result) != 3 or result[2] is None:
            raise ValueError('native screen fingerprints missing')
        candidates, merits, fingerprints = map(np.asarray, result)
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        feasible = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(candidates) != 1024 or len(losses) != 1024:
            raise ValueError('native screen incomplete')
        row['initial_screen'] = retain(directory/'initial-screen.npz', dict(candidates=candidates,
            merits=merits, losses=losses, feasible=feasible, fingerprints=fingerprints))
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
                    fitness, behavior = inner._merit_chunked(obj, points, collect_fp=True)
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
                row['proposal_arrays'] = retain(directory/'proposals.npz', dict(candidates=np.stack(xs),
                    merits=np.stack(ms), losses=np.stack(ls), feasible=np.stack(fs),
                    fingerprints=np.stack(fps), events=np.asarray(events), centers=initial))
                row['proposal'] = dict(generations=len(events), evaluations=sum(len(x) for x in xs),
                    seconds=float(obj.time_elapsed)-started, start_seconds=started,
                    end_seconds=float(obj.time_elapsed), method='U', strategies=engine.summary())
        whole, scores, behavior = np.concatenate([candidates, *xs]), np.concatenate([merits, *ms]), np.concatenate([fingerprints, *fps])
        keep = select(whole, scores, behavior)
        admission = dict(keep=keep, points=whole, merits=scores, fingerprints=behavior)
        origins = np.concatenate([np.full(1024, -1), np.repeat(np.asarray(events)[:, 1].astype(int), POPULATION)])
        row['portfolio_selection'] = retain(directory/'portfolio-selection.npz', dict(selected_indices=keep,
            selected_origins=origins[keep], selected_merits=scores[keep], population=np.repeat(np.arange(2), 8)))
        row['handoff_pool'] = retain(directory/'handoff-pool.npz', dict(candidates=whole, merits=scores, fingerprints=behavior))
        return whole, scores, behavior

    def admit(obj, candidates, merits, fingerprints):
        del obj
        if admission is None or row.get('portfolio_admission_called', 0):
            raise ValueError('portfolio admission lifecycle differs')
        for actual, name in ((candidates, 'points'), (merits, 'merits'), (fingerprints, 'fingerprints')):
            np.testing.assert_array_equal(actual, admission[name])
        row['portfolio_admission_called'] = 1
        row['method_mechanism']['admission_complete'] = True
        return admission['keep'].copy()

    def observe(obj, points, *args, **kwargs):
        if 'selected_starts' not in row:
            if admission is None or row.get('portfolio_admission_called') != 1:
                raise ValueError('gradient before portfolio admission')
            np.testing.assert_array_equal(points, admission['points'][admission['keep']])
            row['selected_starts'] = retain(directory/'selected-starts.npz', dict(candidates=np.asarray(points)))
            row['main_started_seconds'] = float(obj.time_elapsed)
        before = int(obj.eval_count)
        result = gradient(obj, points, *args, **kwargs)
        inner._portfolio.evaluation_counts = (before, int(obj.eval_count))
        return result

    algorithm._screen_once, algorithm._chunked_vg_aux = acquire, observe
    inner._portfolio_admission = admit
    return algorithm


def verify(row, directory, pilot=False):
    from .portfolio_validation import verify as validate
    return validate(row, directory, pilot)
