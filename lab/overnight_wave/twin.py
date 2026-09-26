"""Two protected native demes with PORTFOLIO's unchanged clocks and restarts."""
import numpy as np
from lab.second_wave import portfolio
from lab.second_wave.portfolio_audit import Audit
from lab.reset_age.algorithm import FreshAlgorithm
from lab.public_reference.screen_audit import retain
from .memory import verify_policy


def select(candidates, merits, fingerprints):
    """Sequential disjoint 4-best/4-diverse groups from the one native screen."""
    x, score, fp = map(np.asarray, (candidates, merits, fingerprints))
    if x.ndim != 2 or len(x) != 1024 or score.shape != (1024,) or fp.ndim != 2 or len(fp) != 1024:
        raise ValueError('twin requires complete native acquisition')
    eligible = np.flatnonzero(np.isfinite(score) & np.isfinite(x).all(axis=1) & np.isfinite(fp).all(axis=1))
    if len(eligible) < 16:
        raise ValueError('native screen has fewer than sixteen eligible points')
    order = eligible[np.argsort(score[eligible], kind='stable')]
    chosen = []
    for _ in range(2):
        available = order[~np.isin(order, chosen)]
        best, remaining = list(available[:4]), available[4:68]
        sd = fp[available[:68]].std(axis=0)
        sd[sd < 1e-12] = 1.
        distance = np.linalg.norm((fp[remaining, None, :]-fp[best][None, :, :])/sd, axis=-1).min(axis=1)
        for _ in range(4):
            pick = int(np.argmax(distance))
            best.append(int(remaining[pick]))
            distance = np.minimum(distance, np.linalg.norm((fp[remaining]-fp[remaining[pick]])/sd, axis=1))
            distance[np.isin(remaining, best)] = -np.inf
        chosen.extend(best)
    return np.asarray(chosen, dtype=np.int64)


def build(path, directory, row, seed):
    del seed  # No proposal RNG is consumed; native acquisition uses optimizer seed.
    module = portfolio.load(path)
    algorithm = FreshAlgorithm(module)
    inner = algorithm.inner
    expected = dict(n_chains=16, deme2_frac=.5, deme_select='within', crossover_frac=0.,
        es_frac=0., polyak_ema=0., kick_mode='donor', kick_diverse=True,
        select_keep_moments=False, polish_start=0.)
    if any(getattr(inner, name) != value for name, value in expected.items()):
        raise ValueError('submitted source partition or restart configuration differs')
    inner._portfolio = Audit(directory, row)
    row['algorithm_source'] = dict(module.source_fork, select_keep_moments=False)
    row['method_mechanism'] = dict(method='NATIVE_TWIN', expected_native=1024,
        expected_proposals=0, admission_complete=False, protected_population_sizes=[8, 8],
        corrected_per_population=[4, 4], select_keep_moments=False)
    row['portfolio_semantics'] = dict(native_slots=list(range(16)),
        deme0=list(range(8)), deme1=list(range(8, 16)),
        deme0_kicks='submitted adaptive deme0', deme1_kicks='submitted scheduled deme1',
        corrected_slots=list(range(0, 16, 2)),
        selection='sequential disjoint four best then four max-min standardized fingerprints',
        donor_diversity_reference='all surviving slots across both demes')
    screen, gradient = algorithm._screen_once, algorithm._chunked_vg_aux
    admission = None

    def acquire(obj, *args, **kwargs):
        nonlocal admission
        if admission is not None:
            raise ValueError('twin acquisition may run only once')
        before = len(obj.loss_history)
        result = screen(obj, *args, **kwargs)
        if len(result) != 3 or result[2] is None:
            raise ValueError('native fingerprints missing')
        candidates, merits, fingerprints = map(np.asarray, result)
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        feasible = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(losses) != 1024 or len(feasible) != 1024:
            raise ValueError('native screen incompletely logged')
        row['initial_screen'] = retain(directory/'initial-screen.npz', dict(candidates=candidates,
            merits=merits, losses=losses, feasible=feasible, fingerprints=fingerprints))
        keep = select(candidates, merits, fingerprints)
        admission = dict(keep=keep, candidates=candidates, merits=merits, fingerprints=fingerprints)
        row['proposal'] = dict(generations=0, evaluations=0, seconds=0., method='none')
        row['portfolio_selection'] = retain(directory/'portfolio-selection.npz', dict(selected_indices=keep,
            selected_origins=np.full(16, -1, dtype=int), selected_merits=merits[keep],
            population=np.repeat(np.arange(2), 8)))
        row['handoff_pool'] = retain(directory/'handoff-pool.npz',
            dict(candidates=candidates, merits=merits, fingerprints=fingerprints))
        return candidates, merits, fingerprints

    def admit(obj, candidates, merits, fingerprints):
        del obj
        if admission is None or row.get('portfolio_admission_called', 0):
            raise ValueError('twin admission lifecycle differs')
        for actual, name in ((candidates, 'candidates'), (merits, 'merits'), (fingerprints, 'fingerprints')):
            np.testing.assert_array_equal(actual, admission[name])
        row['portfolio_admission_called'] = 1
        row['method_mechanism']['admission_complete'] = True
        return admission['keep'].copy()

    def observe(obj, points, *args, **kwargs):
        if 'selected_starts' not in row:
            if admission is None or row.get('portfolio_admission_called') != 1:
                raise ValueError('gradient before twin admission')
            np.testing.assert_array_equal(points, admission['candidates'][admission['keep']])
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
    return verify_policy(row, directory, pilot, 'NATIVE_TWIN', select)
