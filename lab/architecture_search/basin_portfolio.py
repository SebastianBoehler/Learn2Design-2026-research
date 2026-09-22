"""Persistent Adam anchors and long-lived scouts selected by refined archives."""
from dataclasses import dataclass

import numpy as np

CHAINS = 16
ANCHORS = np.arange(0, CHAINS, 2)
SCOUTS = np.arange(1, CHAINS, 2)
EVENTS = (3600., 7200.)
MIN_LIFETIME = 3600.
SIGMA = .4


@dataclass
class Population:
    x: np.ndarray
    m: np.ndarray
    v: np.ndarray
    age: np.ndarray
    birth: np.ndarray
    archive_x: np.ndarray
    archive_merit: np.ndarray
    feasible_x: np.ndarray
    feasible_loss: np.ndarray

    @classmethod
    def create(cls, starts, birth=0.):
        x = np.asarray(starts, dtype=np.float64).copy()
        return cls(x, np.zeros_like(x), np.zeros_like(x),
                   np.zeros(CHAINS, dtype=np.int64), np.full(CHAINS, float(birth)),
                   x.copy(), np.full(CHAINS, np.inf),
                   x.copy(), np.full(CHAINS, np.inf))

    def arrays(self):
        return {key: value.copy() for key, value in vars(self).items()}


def observe(population, result):
    """Archive only finite evaluated points; mirror native feasibility merit."""
    loss = np.asarray(result.loss, dtype=np.float64)
    penalty = np.asarray(result.penalty, dtype=np.float64)
    feasible = np.asarray(result.feasible, dtype=bool)
    if loss.shape != (CHAINS,) or penalty.shape != loss.shape or feasible.shape != loss.shape:
        raise ValueError('invalid evaluation result shapes')
    valid = np.isfinite(loss) & np.all(np.isfinite(population.x), axis=1)
    merit = np.where(feasible, loss, 1000. + penalty)
    improved = valid & np.isfinite(merit) & (merit < population.archive_merit)
    population.archive_merit[improved] = merit[improved]
    population.archive_x[improved] = population.x[improved]
    improved_feasible = valid & feasible & (loss < population.feasible_loss)
    population.feasible_loss[improved_feasible] = loss[improved_feasible]
    population.feasible_x[improved_feasible] = population.x[improved_feasible]


def adam_step(population, gradient, elapsed):
    """Clip each gradient to norm one, preserving per-lineage moment age."""
    g = np.asarray(gradient, dtype=np.float64).copy()
    if g.shape != population.x.shape:
        raise ValueError('invalid gradient shape')
    bad = ~np.isfinite(g)
    g[bad] = 0.
    # Rescaling first avoids overflow when squaring finite extreme gradients.
    scale = np.maximum(np.max(np.abs(g), axis=1), 1.)
    scaled = g / scale[:, None]
    norm = np.linalg.norm(scaled, axis=1)
    g = scaled / np.maximum(1. / scale, norm)[:, None]
    population.age += 1
    population.m = .9 * population.m + .1 * g
    population.v = .99 * population.v + .01 * np.square(g)
    mhat = population.m / (1. - .9 ** population.age[:, None])
    vhat = population.v / (1. - .99 ** population.age[:, None])
    lr = .2 - .18 * np.clip(float(elapsed) / 14400., 0., 1.)
    population.x -= lr * mhat / (np.sqrt(vhat) + 1e-8)
    if not np.isfinite(population.x).all():
        raise ValueError('nonfinite Adam population')
    return int(bad.sum())


def replace_scouts(population, candidates, merits, rng, elapsed, event):
    """Replace exactly four eligible scouts; return replayable complete evidence."""
    before = population.arrays()
    eligible = SCOUTS[float(elapsed) - population.birth[SCOUTS] >= MIN_LIFETIME]
    if len(eligible) < 4:
        raise ValueError('fewer than four scouts meet minimum lifetime')
    # Descending stable order makes index order the tie breaker, including inf.
    selected = eligible[np.argsort(-population.archive_merit[eligible], kind='stable')[:4]]
    finite_feasible = np.flatnonzero(np.isfinite(population.feasible_loss))
    if len(finite_feasible):
        parent_order = finite_feasible[np.argsort(
            population.feasible_loss[finite_feasible], kind='stable')]
        archive_kind = 'feasible'
        archive_points = population.feasible_x
    else:
        finite = np.flatnonzero(np.isfinite(population.archive_merit))
        if not len(finite):
            raise ValueError('no finite refined archive for parent selection')
        parent_order = finite[np.argsort(population.archive_merit[finite], kind='stable')]
        archive_kind = 'finite_merit_no_feasible_archive'
        archive_points = population.archive_x
    archive_indices = np.resize(parent_order[:2], 2)
    screen_order = np.argsort(merits, kind='stable')[:256]
    if len(screen_order) != 256 or not np.isfinite(merits[screen_order]).all():
        raise ValueError('initial screen requires 256 finite ranked candidates')
    screen_indices = rng.choice(screen_order, size=2, replace=False)
    parents = np.concatenate([archive_points[archive_indices], candidates[screen_indices]])
    noise = rng.normal(size=parents.shape)
    proposals = parents + SIGMA * noise
    population.x[selected] = proposals
    population.m[selected] = 0.
    population.v[selected] = 0.
    population.age[selected] = 0
    population.birth[selected] = float(elapsed)
    population.archive_merit[selected] = np.inf
    population.feasible_loss[selected] = np.inf
    population.archive_x[selected] = proposals
    population.feasible_x[selected] = proposals
    survivor = np.setdiff1d(np.arange(CHAINS), selected)
    after = population.arrays()
    for name in before:
        np.testing.assert_array_equal(before[name][survivor], after[name][survivor])
    arrays = {f'before_{key}': value for key, value in before.items()}
    arrays.update({f'after_{key}': value for key, value in after.items()})
    arrays.update(eligible=eligible, replaced=selected, survivors=survivor,
                  archive_parent_indices=archive_indices, screen_parent_indices=screen_indices,
                  parents=parents, noise=noise, proposals=proposals)
    metadata = dict(event_seconds=float(event), actual_seconds=float(elapsed),
                    replaced=selected.tolist(), anchor_indices=ANCHORS.tolist(),
                    archive_parent_kind=archive_kind, sigma=SIGMA,
                    minimum_lifetime=float(np.min(float(elapsed) - before['birth'][selected])))
    return arrays, metadata


def run(evaluator, starts, candidates, merits, rng):
    """Run one four-hour, 16-chain policy using only the supplied logged adapter."""
    starts = np.asarray(starts, dtype=np.float64)
    candidates = np.asarray(candidates, dtype=np.float64)
    merits = np.asarray(merits, dtype=np.float64)
    if starts.ndim != 2 or starts.shape[0] != CHAINS:
        raise ValueError('expected native sixteen starts')
    if candidates.shape != (1024, starts.shape[1]) or merits.shape != (1024,):
        raise ValueError('expected complete native screening pool')
    if not np.isfinite(starts).all() or not np.isfinite(candidates).all():
        raise ValueError('nonfinite initial coordinates')
    if np.isnan(merits).any() or np.isfinite(merits).sum() < 256:
        raise ValueError('insufficient finite screen merits')
    started = float(evaluator.elapsed)
    events = tuple(started + offset for offset in EVENTS)
    population = Population.create(starts, birth=started)
    event_index, iteration = 0, 0
    evaluator.record('basin_start', anchors=ANCHORS.tolist(), scouts=SCOUTS.tolist(),
                     events=list(events), local_started_seconds=started, minimum_lifetime=MIN_LIFETIME,
                     initial=evaluator.retain('basin-initial', population.arrays()))
    try:
        while not evaluator.exhausted:
            result = evaluator.evaluate(population.x.copy(), gradients=True)
            invalid = ~np.isfinite(np.asarray(result.loss)) | ~np.isfinite(population.x).all(axis=1)
            if invalid.any():
                evaluator.record('basin_invalid_current', iteration=iteration + 1,
                                 slots=np.flatnonzero(invalid).tolist())
            observe(population, result)
            iteration += 1
            bad = adam_step(population, result.grad, evaluator.elapsed)
            if bad:
                evaluator.record('basin_nonfinite_gradient', iteration=iteration, entries_zeroed=bad)
            while event_index < len(events) and evaluator.elapsed >= events[event_index]:
                if evaluator.exhausted:
                    break
                arrays, metadata = replace_scouts(population, candidates, merits, rng,
                                                  evaluator.elapsed, events[event_index])
                retained = evaluator.retain(f'basin-cohort-{event_index}', arrays)
                evaluator.record('basin_replacement', **metadata, retained=retained)
                event_index += 1
    finally:
        evaluator.record('basin_finish', iterations=iteration, replacements=event_index,
                         elapsed=float(evaluator.elapsed),
                         retained=evaluator.retain('basin-final', population.arrays()))
